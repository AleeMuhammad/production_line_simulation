from flask import Flask, jsonify, render_template
import heapq
import numpy as np
import time

app = Flask(__name__)

# ---- Simulation Logic ----
def simulate_with_events():
    working = 15
    breakdown_heap = []
    repair_heap = []
    current_time = 0.0
    events = []  # Store event details

    # Initialize: Schedule first breakdowns
    for i in range(15):
        inter_time = max(0.01, np.random.normal(250, 60))
        t = current_time + inter_time
        heapq.heappush(breakdown_heap, (t, i))  # Include line ID

    while True:
        next_bd = breakdown_heap[0][0] if breakdown_heap else float('inf')
        next_rep = repair_heap[0][0] if repair_heap else float('inf')
        next_time = min(next_bd, next_rep)
        if next_time == float('inf'):
            break

        current_time = next_time

        if next_bd < next_rep:
            # Breakdown event
            t, line_id = heapq.heappop(breakdown_heap)
            working -= 1
            events.append({
                'time': round(current_time, 2),
                'event_type': 'Breakdown',
                'working_lines': working,
                'details': f'Line {line_id} broke down'
            })
            if working < 10:
                break
            # Schedule repair
            repair_time = max(0.01, np.random.normal(120, 40))
            rep_time = current_time + repair_time
            heapq.heappush(repair_heap, (rep_time, line_id))
        else:
            # Repair event
            t, line_id = heapq.heappop(repair_heap)
            working += 1
            events.append({
                'time': round(current_time, 2),
                'event_type': 'Repair',
                'working_lines': working,
                'details': f'Line {line_id} repaired'
            })
            # Schedule next breakdown
            inter_time = max(0.01, np.random.normal(250, 60))
            bd_time = current_time + inter_time
            heapq.heappush(breakdown_heap, (bd_time, line_id))

    return events, round(current_time, 2)


# ---- API ROUTES ----

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/simulate', methods=['GET'])
def simulate():
    np.random.seed(int(time.time()))
    events, halt_time = simulate_with_events()
    return jsonify({
        'events': events,
        'halt_time': halt_time
    })


if __name__ == '__main__':
    app.run(debug=True)

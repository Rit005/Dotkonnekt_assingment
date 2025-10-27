from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
import threading
from datetime import datetime, timedelta

# Allow cross-origin requests
app = Flask(__name__)
CORS(app)

tasks ={}   # Stores all tasks by ID
timers= {}  #Stores Timer objects

# Function to schedule a task
def schedule_task_internal(task):
    delay_seconds =max(0,task['delay_seconds'])

    # Function that runs when timer finish
    def complete_task():
        stored = tasks.get(task['id'])
        if stored and stored['status'] =='pending':
            stored['status'] ='completed'
            stored['completed_at']= datetime.utcnow().isoformat()
            tasks[task['id']] =stored
            timers.pop(task['id'],None)
            print(f"Task {task['id']} completed:\"{task['message']}\"")

    timer = threading.Timer(delay_seconds,complete_task) 
    timer.start()
    timers[task['id']]= timer  

# ---------------------- ROUTES ----------------------#

# Schedule a new task
@app.route('/schedule', methods=['POST'])
def schedule_task():
    data = request.json
    message =data.get('message')
    delay= data.get('delay')

    if not isinstance(message, str) or message.strip() == '':
        return jsonify({'error':'message must be non-empty'}), 400

    try:
        delay_seconds = float(delay)
        if delay_seconds < 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({'error':'delay is required and must be a non-negative number'}), 400

    # Create task object
    task_id = str(uuid.uuid4())
    now = datetime.utcnow()
    task = {
        'id': task_id,
        'message': message.strip(),
        'delay_seconds':delay_seconds,
        'scheduled_at':now.isoformat(),
        'execute_at': (now +timedelta(seconds=delay_seconds)).isoformat(),
        'status': 'pending'
    }

    tasks[task_id] = task
    schedule_task_internal(task)
    return jsonify({'task': task}), 201

# Get all tasks
@app.route('/tasks',methods=['GET'])
def get_tasks():
    status_filter = request.args.get('status')
    allowed = ['pending','completed', 'cancelled', None]
    if status_filter not in allowed:
        return jsonify({'error':'invalid status filter'}), 400

    filtered_tasks = [t for t in tasks.values() if status_filter is None or t['status'] == status_filter]
    filtered_tasks.sort(key=lambda x: x['scheduled_at'])
    return jsonify({'tasks':filtered_tasks})

#Get a task by ID
@app.route('/tasks/<task_id>',methods=['GET'])
def get_task(task_id):
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': 'task not found'}), 404
    return jsonify({'task': task})

# Cancel pending task
@app.route('/cancel/<task_id>',methods=['DELETE'])
def cancel_task(task_id):
    task = tasks.get(task_id)
    if not task:
        return jsonify({'error': 'task not found'}), 404
    if task['status'] != 'pending':
        return jsonify({'error': f'task is not pending (current status: {task["status"]})'}), 400

    timer = timers.get(task_id)
    if timer:
        timer.cancel()
        timers.pop(task_id, None)
    task['status'] ='cancelled'
    task['cancelled_at'] = datetime.utcnow().isoformat()
    tasks[task_id] = task
    return jsonify({'success': True,'task': task})

# homepage
@app.route('/')
def index():
    return """
    <html>
      <head><title>In-Memory Task Scheduler</title></head>
      <body style="font-family:Arial; background:#121212; color:#f8f9fa; padding:40px;">
        <h1 style="color:#00bfff;">In-Memory Task Scheduler API</h1>
        <ul>
          <li>POST /schedule — Schedule a task (message, delay in seconds)</li>
          <li>GET /tasks — View all tasks</li>
          <li>GET /tasks/&lt;id&gt; — Get task details</li>
          <li>DELETE /cancel/&lt;id&gt; — Cancel a pending task</li>
        </ul>
        <p style="color:#aaa;">Built using Flask | Python Version of Dotkonnekt Assignment</p>
      </body>
    </html>
    """

# Run app
if __name__ == '__main__':
    app.run(port=3000,debug=True)

from flask import Flask, render_template
from flask_socketio import SocketIO
import paho.mqtt.client as mqtt
import ssl
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_iot_key'
socketio = SocketIO(app, cors_allowed_origins="*")

# ---------------- MQTT CONFIG ----------------
MQTT_BROKER = "d8cbb87d205f4c088ce882377b9fe146.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_USERNAME = "bobby"
MQTT_PASSWORD = "Bavi@1126"

# Define topics for ALL nodes
TOPIC_NODE1_STATUS = "project/node1/status"
TOPIC_NODE1_COMMAND = "project/node1/command"

TOPIC_NODE2_STATUS = "project/node2/status"
TOPIC_NODE2_COMMAND = "project/node2/command"

TOPIC_NODE3_STATUS = "project/node3/status"
TOPIC_NODE3_COMMAND = "project/node3/command"

# ---------------- MQTT CALLBACKS ----------------
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to HiveMQ Cloud!")
        # Subscribe to all status topics
        client.subscribe(TOPIC_NODE1_STATUS)
        client.subscribe(TOPIC_NODE2_STATUS)
        client.subscribe(TOPIC_NODE3_STATUS)
    else:
        print("Failed to connect. Code:", rc)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        
        # Route the data to the correct frontend event based on the topic
        if msg.topic == TOPIC_NODE1_STATUS:
            socketio.emit('update_node1', payload)
        elif msg.topic == TOPIC_NODE2_STATUS:
            socketio.emit('update_node2', payload)
        elif msg.topic == TOPIC_NODE3_STATUS:
            socketio.emit('update_node3', payload)
            
    except Exception as e:
        print(f"Error processing MQTT message: {e}")

# ---------------- MQTT CLIENT SETUP ----------------
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
mqtt_client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
mqtt_client.tls_set(tls_version=ssl.PROTOCOL_TLS)

mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

print("Connecting to HiveMQ...")
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()

# ---------------- FLASK ROUTES ----------------
@app.route('/')
def index():
    return render_template('index.html')

# ---------------- SOCKETIO EVENTS ----------------
@socketio.on('connect')
def test_connect():
    print("Client connected to Socket.IO!")

@socketio.on('disconnect')
def test_disconnect():
    print("Client disconnected from Socket.IO!")

# Node 1 Commands (Circuit Breaker)
@socketio.on('send_command')
def handle_node1_command(data):
    print("Command for Node 1:", data)
    mqtt_client.publish(TOPIC_NODE1_COMMAND, json.dumps(data))

# Node 2 Commands (Smart Lighting)
@socketio.on('send_node2_command')
def handle_node2_command(data):
    print("Command for Node 2:", data)
    mqtt_client.publish(TOPIC_NODE2_COMMAND, json.dumps(data))

# Node 3 Commands (Temp & Fan)
@socketio.on('send_node3_command')
def handle_node3_command(data):
    print("Command for Node 3:", data)
    mqtt_client.publish(TOPIC_NODE3_COMMAND, json.dumps(data))

# ---------------- MAIN ----------------
if __name__ == '__main__':
    print("Starting Flask Server...")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, use_reloader=False, allow_unsafe_werkzeug=True)
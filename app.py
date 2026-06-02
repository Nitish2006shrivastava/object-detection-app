from flask import Flask, render_template, Response
from flask_cors import CORS
import cv2
from ultralytics import YOLO
from tracker import EuclideanDistTracker

app = Flask(__name__, static_folder='static', template_folder='static')
CORS(app)

# Initialize YOLOv8 Model (First run par internet se auto-download hoga)
model = YOLO('yolov8n.pt')

# Initialize Tracker
tracker = EuclideanDistTracker()

# Laptop ka default webcam on karne ke liye (0 Matlab primary webcam)
cap = cv2.VideoCapture(0)

def generate_frames():
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            # Step 1: Current frame par YOLOv8 Object Detection chalu karna
            results = model(frame, stream=True)
            
            detections = []
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    # Bounding box ki coordinates (x1, y1, x2, y2) nikalna
                    x1, y1, x2, y2 = box.xyxy[0]
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                    w, h = x2 - x1, y2 - y1
                    
                    # Object ki category/class name pata karna (jaise 'person', 'cell phone')
                    cls = int(box.cls[0])
                    class_name = model.names[cls]
                    
                    detections.append([x1, y1, w, h, class_name])

            # Step 2: Custom Tracker ki madad se ID track karna
            boxes_ids = tracker.update([d[:4] for d in detections])
            
            # Step 3: Screen par boxes, labels aur Unique Tracking ID draw karna
            for box_id in boxes_ids:
                x, y, w, h, id = box_id
                
                label = "Object"
                for d in detections:
                    if abs(d[0]-x) < 5 and abs(d[1]-y) < 5:
                        label = d[4]
                        break

                # Object ke upar blue color ka rectangular box banana
                cv2.rectangle(frame, (x, y), (x + w, y + h), (248, 189, 56), 2)
                
                # Bounding box ke upar Tracking ID text likhna
                text = f"{label.upper()} ID: {id}"
                cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (56, 189, 248), 2)

            # Step 4: Video frames ko JPEG format me convert karke frontend par stream karna
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    # Frontend HTML file ko load karna
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    # Real-time processed AI video feed ko web browser me stream karna
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
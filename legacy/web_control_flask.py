# file name: web_control_center_flask.py

# libraries
import os
import time
import cv2
from flask import Flask, render_template, Response
from picamera2 import Picamera2

from motor_module import *

app = Flask(__name__)

# create directory for dataset images
SAVE_DIR = 'dataset_images'
os.makedirs(SAVE_DIR, exist_ok=True)

# global variable for camera
cam = Picamera2()
current_frame = None    # variable to store the latest frame for capturing images

# function to stream the camera video
def gen_frames():
    global current_frame
    while True:
        # 1. get 1 frame from the camera
        frame = cam.capture_array()
        
        # 2. copy the original frame for capturing images
        current_frame = frame.copy()
        
        # 3. compress the frame to JPEG format for streaming to the web
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        
        # 4. stream the frame continuously (yield)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# ----------------- web routing (API) -----------------

@app.route('/')
def index():
    """show the index.html page when the user first visits"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """provide the live video to the <img> tag in the HTML page"""
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/action/<cmd>')
def action(cmd):
    """handle the command to move the motor when the HTML button is pressed"""
    speed = 0.6  # base speed for moving the motor (70% for safety)
    
    if cmd == 'forward':
        move_forward(speed)
    elif cmd == 'backward':
        move_backward(speed)
    elif cmd == 'left':
        move_curve_left(speed)
    elif cmd == 'right':
        move_curve_right(speed)
    elif cmd == 'stop':
        move_stop()
        
    return "OK" # short response to prevent the web page from refreshing

@app.route('/capture')
def capture():
    """save the image to the folder when the capture button is pressed"""
    global current_frame
    if current_frame is not None:
        # create a filename with a timestamp to avoid collisions
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        filename = f'img_{timestamp}.jpg'
        filepath = os.path.join(SAVE_DIR, filename)
        
        # save
        cv2.imwrite(filepath, current_frame)
        return f'Success! {filename} saved successfully'
    
    return "Error: Camera frame is not available."

# ----------------- main execution and safety -----------------

def main():
    print('initialize the camera...')
    # apply the BGR format for optimal resolution for vision operations and streaming
    config = cam.create_preview_configuration(
        main={'size': (320, 240), 'format': 'BGR888'}
    )
    cam.configure(config)
    cam.start()
    
    print("-" * 40)
    print("AI-Rover web server has started!")
    print("Access the web browser on your smartphone with the following address.")
    print("http://[Raspberry Pi IP address]:5000")
    print("To stop the server, press Ctrl+C in the terminal.")
    print("-" * 40)
    
    try:
        # run the web server (host='0.0.0.0' means allowing external smartphone access)
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\nThe server is stopped by the user request.")
        
    finally:
        move_stop()
        cam.stop()
        print("Hardware resources are safely released.")

if __name__ == '__main__':
    main()
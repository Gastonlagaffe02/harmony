from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
import yt_dlp
import os
import uuid
import threading
import socket

app = Flask(__name__)
# Allow all origins for mobile development
CORS(app, origins=["*"])

# Configuration
DOWNLOAD_FOLDER = 'downloads'
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def cleanup_file(file_path, delay=300):
    """Clean up downloaded files after 5 minutes"""
    def remove_file():
        import time
        time.sleep(delay)
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"Cleaned up: {file_path}")
        except Exception as e:
            print(f"Error cleaning up {file_path}: {e}")
    
    threading.Thread(target=remove_file).start()

@app.route('/')
def index():
    return jsonify({"message": "Sidemen Audio Downloader API is running!"})

@app.route('/api/download', methods=['POST'])
def download_audio():
    try:
        # Handle CORS preflight
        if request.method == 'OPTIONS':
            return '', 200
        
        data = request.get_json()
        video_id = data.get('video_id')
        
        if not video_id:
            return jsonify({'error': 'Video ID is required'}), 400
        
        # Construct YouTube URL
        youtube_url = f'https://www.youtube.com/watch?v={video_id}'
        unique_id = str(uuid.uuid4())
        output_template = os.path.join(DOWNLOAD_FOLDER, f'{unique_id}_%(title)s.%(ext)s')
        
        # yt-dlp configuration for audio only
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            original_filename = ydl.prepare_filename(info)
            mp3_file = original_filename.rsplit('.', 1)[0] + '.mp3'
            
            if os.path.exists(mp3_file):
                # Schedule cleanup
                cleanup_file(mp3_file)
                
                return jsonify({
                    'success': True,
                    'download_url': f'/api/download-file/{unique_id}',
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0)
                })
            else:
                return jsonify({'error': 'Failed to convert audio'}), 500
                
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-file/<file_id>')
def download_file(file_id):
    try:
        # Find the file with the matching UUID
        for file in os.listdir(DOWNLOAD_FOLDER):
            if file.startswith(file_id):
                file_path = os.path.join(DOWNLOAD_FOLDER, file)
                # Get the original title from filename
                original_name = '_'.join(file.split('_')[1:])
                return send_file(file_path, as_attachment=True, download_name=original_name)
        
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/video-info/<video_id>')
def get_video_info(video_id):
    try:
        youtube_url = f'https://www.youtube.com/watch?v={video_id}'
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=False)
            
            return jsonify({
                'title': info.get('title'),
                'duration': info.get('duration'),
                'thumbnail': info.get('thumbnail'),
                'channel': info.get('uploader'),
                'view_count': info.get('view_count')
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search', methods=['GET'])
def search_videos():
    try:
        query = request.args.get('q', '')
        if not query:
            return jsonify({'error': 'Search query is required'}), 400
        
        # Search YouTube using yt-dlp
        search_query = f"ytsearch5:{query}"  # Get top 5 results
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            results = ydl.extract_info(search_query, download=False)
            
            videos = []
            if results and 'entries' in results:
                for entry in results['entries']:
                    videos.append({
                        'id': entry.get('id'),
                        'title': entry.get('title'),
                        'channel': entry.get('channel') or entry.get('uploader'),
                        'duration': entry.get('duration'),
                        'thumbnail': entry.get('thumbnail') or f"https://img.youtube.com/vi/{entry.get('id')}/mqdefault.jpg",
                        'view_count': entry.get('view_count')
                    })
            
            return jsonify({'results': videos})
            
    except Exception as e:
        print(f"Search error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/server-ip')
def get_server_ip():
    try:
        # Get the local IP address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # Connect to an external address (doesn't actually send data)
            s.connect(('8.8.8.8', 80))
            ip_address = s.getsockname()[0]
        finally:
            s.close()
        
        return jsonify({
            'ip': ip_address,
            'port': 5000,
            'url': f'http://{ip_address}:5000'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Run on all interfaces to allow mobile access
    # Print the server IP on startup
    import os
    
    # Get port from environment variable (for cloud deployment) or use 5000
    port = int(os.environ.get('PORT', 5000))
    
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
        s.close()
        print(f"\n{'='*50}")
        print(f"Server running on: http://{local_ip}:{port}")
        print(f"Use this URL in your mobile app")
        print(f"{'='*50}\n")
    except:
        print(f"Server starting on port {port}")
    
    # Use debug=False in production
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
# Sidemen Audio Downloader - Backend

Flask backend for downloading YouTube videos as MP3 files.

## Features

- YouTube video search
- Video information retrieval
- MP3 conversion and download
- Automatic file cleanup
- CORS enabled for mobile apps

## Deployment

### Render (Recommended)

1. Fork/clone this repository
2. Sign up at https://render.com
3. Create new Web Service
4. Connect your repository
5. Render will auto-detect settings from `render.yaml`
6. Deploy!

Your backend will be available at: `https://your-app-name.onrender.com`

### Local Development

```bash
pip install -r requirements.txt
python app.py
```

Server runs on http://localhost:5000

## API Endpoints

- `GET /` - Health check
- `GET /api/search?q={query}` - Search YouTube videos
- `GET /api/video-info/{video_id}` - Get video details
- `POST /api/download` - Download video as MP3
- `GET /api/download-file/{file_id}` - Download converted file
- `GET /api/server-ip` - Get server IP address

## Requirements

- Python 3.11+
- FFmpeg (for audio conversion)
- See `requirements.txt` for Python packages

## Environment Variables

- `PORT` - Server port (default: 5000)
- `FLASK_ENV` - Set to 'production' for production mode

## Notes

- Downloaded files are automatically cleaned up after 5 minutes
- Free tier on Render spins down after 15 minutes of inactivity
- First request after spin-down takes ~30 seconds

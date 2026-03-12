# GramShree Backend

Voice-first rural commerce platform backend built with FastAPI.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up PostgreSQL:
```bash
# Create database
createdb gramshree

# Or update DATABASE_URL in .env to point to your PostgreSQL instance
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. Run the server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Key Endpoints

- `POST /api/voice/webhook` - Twilio webhook for voice calls
- `GET /api/listings` - Browse product marketplace
- `POST /api/orders` - Create new order
- `GET /api/logistics/jobs` - Get driver pickup jobs

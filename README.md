# GramShree - Voice-First Rural Commerce Platform

🌾 **ग्रामीण व्यापार के लिए आपका साथी**

A full-stack platform enabling rural farmers and artisans in India to list and sell products via voice calls, with AI-powered processing and integrated logistics.

---

## 🎯 Features

### For Sellers (Farmers/Artisans)
- ☎️ **Voice Listing**: Call toll-free number to list products in Hindi/regional languages
- 💬 **SMS Notifications**: Receive order confirmations via SMS
- 📱 **Web Dashboard**: View listings, orders, and payment history
- 💰 **AI Pricing**: Automatic fair price suggestions

### For Buyers
- 🛒 **Product Marketplace**: Browse local agricultural products
- 🔍 **Smart Filters**: Search by product, location, price
- 🛍️ **Shopping Cart**: Easy checkout process
- 📦 **Order Tracking**: Real-time order status updates

### For Logistics Partners
- 📍 **Route Optimization**: AI-powered pickup clustering
- 🗺️ **Navigation**: Google Maps integration
- 📷 **QR Verification**: Scan QR codes at pickup points
- ✅ **Job Tracking**: Manage pickup status

---

## 🏗️ Technology Stack

**Backend:**
- FastAPI (Python)
- PostgreSQL (Database)
- SQLAlchemy (ORM)
- Twilio (Voice & SMS)
- Bhashini/Google Cloud (Speech-to-Text)

**Frontend:**
- React.js 18
- Progressive Web App (PWA)
- Material-UI
- Axios (API Client)

**AI/ML:**
- NLP for Hindi entity extraction
- Rule-based pricing engine
- Logistics clustering algorithm

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Create database
createdb gramshree

# Run the server
python main.py
```

Backend will run at `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will run at `http://localhost:3000`

---

## 📱 User Flows

### Voice Listing Flow
1. Farmer calls toll-free number: `1800-XXX-XXXX`
2. Says: "मेरे पास 20 किलो गहत दाल है पोस्ट ऑफिस के पास"
3. System transcribes audio (Hindi → Text)
4. NLP extracts: Product, Quantity, Location
5. AI suggests fair price based on location & season
6. SMS sent to farmer with confirmation
7. Product goes live in marketplace

### Buyer Purchase Flow
1. Buyer browses marketplace
2. Adds products to cart
3. Places order
4. Seller receives SMS with confirmation code
5. Seller confirms via missed call or SMS
6. Logistics partner assigned for pickup

### Logistics Flow
1. Driver views assigned pickup jobs
2. Route optimized automatically
3. Navigates to each location
4. Scans QR code at pickup point
5. Marks job as complete
6. Buyer notified of dispatch

---

## 🔑 Environment Variables

**Backend (.env):**
```
DATABASE_URL=postgresql://user:password@localhost:5432/gramshree
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
BHASHINI_API_KEY=your_bhashini_key
RAZORPAY_KEY_ID=your_razorpay_key
```

**Frontend (.env):**
```
REACT_APP_API_URL=http://localhost:8000
```

---

## 📡 API Endpoints

### Voice
- `POST /api/voice/webhook` - Twilio webhook handler
- `POST /api/voice/process_listing/{id}` - Process voice listing
- `POST /api/voice/confirm_order/{code}` - Confirm order via phone

### Listings
- `GET /api/listings` - Get all listings (with filters)
- `POST /api/listings` - Create new listing
- `GET /api/listings/seller/{phone}` - Get seller's listings

### Orders
- `GET /api/orders` - Get orders (buyer/seller view)
- `POST /api/orders` - Create new order
- `PATCH /api/orders/{id}/status` - Update order status

### Logistics
- `GET /api/logistics/jobs` - Get driver's pickup jobs
- `POST /api/logistics/jobs/{id}/scan` - Verify QR code
- `POST /api/logistics/optimize_route` - Optimize pickup route

Full API docs: `http://localhost:8000/docs`

---

## 🎨 Design Philosophy

- **Rural-First**: Designed for low-bandwidth, low-literacy users
- **Bilingual**: Hindi + English throughout the UI
- **Voice-Centric**: Phone call as primary interaction method
- **Offline-Ready**: PWA for offline access
- **Mobile-Optimized**: Responsive design for all screen sizes

---

## 🧪 Testing

### Test Voice Flow (Mock Mode)
Without actual Twilio/Bhashini keys, the system runs in mock mode:
- STT returns sample Hindi transcriptions
- SMS logs to console instead of sending

### Test Users
- **Seller**: +91 98765 43210
- **Buyer**: +91 98765 43211
- **Driver**: +91 98765 43212

---

## 📦 Deployment

### Backend (Railway/Render)
```bash
# Set environment variables in platform
# Deploy backend directory
```

### Frontend (Vercel/Netlify)
```bash
cd frontend
npm run build
# Deploy build/ directory
```

### Database (Supabase/Neon)
- Create PostgreSQL instance
- Update `DATABASE_URL` in backend env

---

## 🤝 Contributing

This is a demo/prototype platform. For production use:
1. Implement proper authentication (JWT/OAuth)
2. Add real payment gateway integration
3. Train custom NLP models for regional dialects
4. Set up proper logging & monitoring
5. Add comprehensive error handling

---

## 📄 License

MIT License - Built for rural empowerment

---

## 🙏 Acknowledgments

- Bhashini for Indian language STT
- Farmers and artisans who inspired this project
- Rural commerce initiatives across India

---

**Made with ❤️ for rural India**

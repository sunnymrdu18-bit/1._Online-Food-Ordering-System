# FOODHUB — Online Food Ordering System

A full-stack hackathon starter using React + Vite, Express, MongoDB, JWT and optional Razorpay integration.

## Features in this starter
- Customer registration/login with bcrypt password hashing and JWT.
- Restaurant profile listing and menu browsing.
- Restaurant menu CRUD API.
- Cart with quantity controls and one-restaurant-per-order validation.
- Order placement, order history and order detail tracking (8-second polling).
- Restaurant order dashboard with status updates and delivered-revenue metric.
- Razorpay server-side order creation and signature verification endpoints.
- Helmet, CORS, request rate limiting, basic input validation and role checks.

## 1. Prerequisites
Install Node.js 20+, MongoDB Community Server (or create a MongoDB Atlas database), and VS Code.

## 2. Start backend
```bash
cd server
npm install
cp .env.example .env
```
Edit `.env`: set a long random `JWT_SECRET`, a valid `MONGO_URI`, and `CLIENT_URL=http://localhost:5173`.
```bash
npm run dev
```
API runs at `http://localhost:5000`. Check `http://localhost:5000/api/health`.

Windows PowerShell copy command: `Copy-Item .env.example .env`.

## 3. Start frontend
Open a second terminal:
```bash
cd client
npm install
npm run dev
```
Open `http://localhost:5173`.

## 4. Add demo restaurant and food
Register a normal user through the website. To provision a restaurant-owner account, use MongoDB Compass and change that user's `role` field to `restaurant`. Sign out and sign in again so the new role is loaded. Then use Postman with the owner's JWT.

Create restaurant:
`POST http://localhost:5000/api/restaurants`
Header: `Authorization: Bearer <owner-token>`
```json
{
  "name": "Spice Garden",
  "description": "Fresh Indian favourites, made to order.",
  "cuisine": ["Indian", "Biryani"],
  "address": "Main Road, Hyderabad",
  "city": "Hyderabad",
  "image": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4",
  "deliveryFee": 30
}
```
Create menu item:
`POST http://localhost:5000/api/foods`
Header: `Authorization: Bearer <owner-token>`
```json
{
  "name": "Paneer Tikka Biryani",
  "description": "Fragrant basmati rice with smoky paneer.",
  "category": "Biryani",
  "price": 229,
  "image": "https://images.unsplash.com/photo-1563379091339-03246963d96c",
  "isVeg": true
}
```
Repeat for more items. Refresh the website to see the restaurant.

## 5. Payment gateway
Cash on delivery works as the demo checkout path. For real Razorpay test payments:
- Create a Razorpay test account and keep test keys only in server `.env`.
- Add `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`.
- Build the browser checkout flow using Razorpay Checkout and call `/api/payments/create-order`, then `/api/payments/verify` after the success callback.
- Never expose the secret key in frontend code. The current UI intentionally flags online payment as requiring gateway wiring rather than falsely claiming it is completed.

## API overview
| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Customer registration |
| POST | `/api/auth/login` | Public | Login |
| GET | `/api/auth/me` | Logged in | Current user |
| GET | `/api/restaurants` | Public | Browse/search restaurants |
| GET | `/api/restaurants/:id` | Public | Restaurant + menu |
| POST | `/api/restaurants` | Restaurant/admin | Create profile |
| POST | `/api/foods` | Restaurant/admin | Add menu item |
| PATCH/DELETE | `/api/foods/:id` | Restaurant/admin | Update/delete menu item |
| POST | `/api/orders` | Customer | Place order |
| GET | `/api/orders/mine` | Customer | Customer order history |
| GET | `/api/orders/restaurant` | Restaurant/admin | Restaurant orders |
| PATCH | `/api/orders/:id/status` | Restaurant/admin | Update order status |
| GET | `/api/orders/:id` | Authorized owner | Track one order |
| POST | `/api/payments/create-order` | Customer | Create Razorpay order |
| POST | `/api/payments/verify` | Customer | Verify payment signature |

## Important production/hackathon hardening before public launch
This is a functional starter, not a certified production payment or delivery platform. Before deployment: add automated tests; strict ownership checks for restaurant profile creation/update; server-side payment webhook verification and idempotency; transactional stock/order handling; address validation; image upload to Cloudinary/S3; email/SMS notifications; audit logs; pagination; stronger Zod schemas for every mutation; CSRF strategy if using cookies; secrets management; monitoring; backups; privacy policy and terms. Do not seed real personal data or use live payment keys in demos.

## Suggested next hackathon milestones
1. Complete Razorpay Checkout frontend and webhook.
2. Add admin menu editor form and restaurant onboarding screens.
3. Add Socket.IO for push-based live tracking instead of polling.
4. Add map-based delivery ETA, coupons, reviews and recommendation module.
5. Add Jest/Supertest tests and deploy with HTTPS.

# Stage 0 – API Integration & Data Processing Assessment

## 📌 Overview

This project implements a FastAPI endpoint that integrates with the Genderize API to classify a name by gender and return a processed, structured response.

The raw API response is transformed according to the assessment requirements.

---

## 🚀 Tech Stack

* Python
* FastAPI
* httpx
* Uvicorn

---

## 📡 Endpoint

### GET `/api/classify?name={name}`

Classifies a given name using the Genderize API and returns a processed response.

---

## ✅ Success Response (200)

```json
{
  "status": "success",
  "data": {
    "name": "john",
    "gender": "male",
    "probability": 0.99,
    "sample_size": 1234,
    "is_confident": true,
    "processed_at": "2026-04-01T12:00:00Z"
  }
}
```

---

## ❌ Error Responses

### 400 – Missing or Empty Name

```json
{
  "status": "error",
  "message": "Missing or empty name parameter"
}
```

### 422 – Invalid Input / No Prediction

```json
{
  "status": "error",
  "message": "No prediction available for the provided name"
}
```

### 502 – Upstream Failure

```json
{
  "status": "error",
  "message": "Upstream service timeout"
}
```

---

## ⚙️ Processing Logic

* Extracts:

  * `gender`
  * `probability`
  * `count` → renamed to `sample_size`

* Computes:

  * `is_confident = true` when:

    * `probability >= 0.7`
    * `sample_size >= 100`

* Adds:

  * `processed_at` → UTC timestamp (ISO 8601)

---

## ⚠️ Edge Case Handling

If Genderize returns:

* `gender: null`
* `count: 0`

The API responds with:

```json
{
  "status": "error",
  "message": "No prediction available for the provided name"
}
```

---

## 🌐 CORS

CORS is enabled with:

```
Access-Control-Allow-Origin: *
```

---

## 🧪 Local Setup

```bash
git clone <your-repo-url>
cd <repo-name>

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

---

## 🌍 Live API

Base URL:

```
https://hng-project-0-production.up.railway.app/
```

Example:

```
https://hng-project-0-production.up.railway.app//api/classify?name=john
```

---

## 📝 Notes

* All errors follow a consistent JSON structure
* Handles external API failures gracefully
* Designed to support multiple concurrent requests
* Response time optimized (excluding external API latency)

---

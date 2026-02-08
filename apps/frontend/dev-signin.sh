#!/bin/bash

# Development only: Quick signin without email verification
# Usage: ./dev-signin.sh test@example.com

EMAIL="${1:-test@example.com}"
BASE_URL="${2:-http://localhost:3000}"

if [[ ! "$EMAIL" =~ "@" ]]; then
  echo "Error: Invalid email format"
  exit 1
fi

echo "🔐 Dev Sign-In Helper"
echo "📧 Email: $EMAIL"
echo "🌐 Base URL: $BASE_URL"
echo "⏳ Signing in..."

RESPONSE=$(curl -s -X POST "$BASE_URL/auth/dev-signin" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"$EMAIL\", \"returnUrl\": \"/dashboard\"}")

SUCCESS=$(echo "$RESPONSE" | grep -o '"success":true')
USERID=$(echo "$RESPONSE" | grep -o '"userId":"[^"]*"' | cut -d'"' -f4)

if [[ ! -z "$SUCCESS" ]]; then
  echo "✅ Success!"
  echo "👤 User ID: $USERID"
  echo "📍 Redirect to: $BASE_URL/dashboard"
  echo ""
  echo "Visit: $BASE_URL/dashboard"
else
  ERROR=$(echo "$RESPONSE" | grep -o '"error":"[^"]*"' | cut -d'"' -f4)
  echo "❌ Failed: ${ERROR:-Unknown error}"
  echo "Raw response: $RESPONSE"
  exit 1
fi

#!/bin/bash
EMAIL="${1:-robin@dieker.it}"
BASE_URL="${2:-http://localhost:3000}"

echo "🚀 Attempting dev-signin for $EMAIL..."

RESULT=$(curl -s -X POST "$BASE_URL/auth/dev-signin" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"$EMAIL\"}")

echo "Response: $RESULT"

LOGIN_LINK=$(echo $RESULT | grep -o '"loginLink":"[^"]*' | cut -d'"' -f4)

if [ ! -z "$LOGIN_LINK" ]; then
  echo -e "\n✅ Login link generated: $LOGIN_LINK"
else
  echo -e "\n❌ Failed to generate login link."
fi

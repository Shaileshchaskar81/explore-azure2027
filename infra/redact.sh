#!/usr/bin/env bash
# Pipeline logs are public: replace IDs and email addresses before printing.
# The azurerm provider also prints an ID that is the base64 of the client, object,
# subscription and tenant IDs (it starts with Y2xpZW50Q29uZmlncy9), so mask that too.
exec sed -u -E \
  -e 's/[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}/<id>/g' \
  -e 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/<email>/g' \
  -e 's/Y2xpZW50Q29uZmlncy9[A-Za-z0-9+\/=_-]*/<encoded-ids>/g'

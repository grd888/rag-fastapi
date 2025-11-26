#!/bin/bash

# Read .env file and export variables
set -a
source .env
set +a

# Create user and grant privileges
psql postgres -c "CREATE USER \"$POSTGRES_USERNAME\" WITH ENCRYPTED PASSWORD '$POSTGRES_PASSWORD';"
psql postgres -c "ALTER USER \"$POSTGRES_USERNAME\" WITH SUPERUSER;"
 
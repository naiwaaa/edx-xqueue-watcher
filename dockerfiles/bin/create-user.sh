#! /bin/sh -e

USERID=$1
USER="watcher"

if [ "$USERID" != "" ] && [ "$USERID" != "0" ]; then
  echo "Creating '$USER' user with id $USERID"
  useradd --home-dir /app --uid "$USERID" "$USER"
  chown -R "$USER":"$USER" /app
else
  echo "Running as root"
fi

#!/bin/sh -e
USER="watcher"

if id -u "$USER" >/dev/null 2>&1; then
  # Change file permissions of mounted volumes
  echo "Setting file permissions for user $USER..."
  find /app -not -user "$USER" -exec chown "$USER":"$USER" {} \+
  echo "File permissions set."

  # Run CMD as user
  exec chroot --userspec="$USER:$USER" --skip-chdir / env HOME=/app "$@"
else
  echo "Running as root user"
  exec "$@"
fi

#!/bin/bash

# Allow local connections to X Server (required for Linux/Mac GUI forwarding)
xhost +local:docker > /dev/null 2>&1

echo "Building Docker Image..."
docker build -t audio-image-converter .

echo "Starting Audio to Image Converter in Docker..."
echo "Note: Your current directory is mapped inside the container at /app/data"
echo "so you can load and save files to your host machine."

mkdir -p ./data

# Run container with X11 socket mounted
docker run -it --rm \
  --name audio-to-image-app \
  --net=host \
  --env="DISPLAY" \
  --volume="$HOME/.Xauthority:/root/.Xauthority:rw" \
  --volume="/tmp/.X11-unix:/tmp/.X11-unix:rw" \
  --volume="$(pwd)/data:/app/data" \
  audio-image-converter

# Clean up X11 permissions
xhost -local:docker > /dev/null 2>&1

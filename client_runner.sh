#!/bin/bash

SERVER_SERVER_NAME="$1"
LOG="$2"
PORT="$3"

for PROTOCOL in "tcp" "udp"
do
	for NUM_OF_CLIENTS in 1 10 100 1000
	do
		for PAYLOAD_SIZE in 64 512 1024 4096 8192
		do
			# printf "Running %s clients with %d clients and payload size of %d bytes\n" "$PROTOCOL" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE"
			python3 client.py --proto "$PROTOCOL" --host "$SERVER_SERVER_NAME" --port "$PORT" --log "$LOG" --requests 100 --clients "$NUM_OF_CLIENTS" --payload-bytes "$PAYLOAD_SIZE" &
            PORT=$((PORT + 1))
		done
	done
done

wait
#!/bin/bash

USERNAME="$1"
SERVER_SERVER_NAME="$2"

PORT=60000

for PROTOCOL in "tcp" "udp"
do
	for NUM_OF_CLIENTS in 1 10 100 1000
	do
		for PAYLOAD_SIZE in 64 512 1024 4096 8192
		do
			printf "Running %s server with %d clients and payload size of %d bytes\n" "$PROTOCOL" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE"
			python3 server.py "--proto $PROTOCOL --port $PORT --log results/results.json --requests 100 --clients $NUM_OF_CLIENTS --payload-bytes $PAYLOAD_SIZE" & || printf "An error occured while trying to run the server. Please try again\n" && exit
            PORT=$((PORT + 1))
			# python3 client.py "--proto $PROTOCOL --host $SERVER_SERVER_NAME --port $PORT --log results/results.json --requests 100 --clients $NUM_OF_CLIENTS --payload-bytes $PAYLOAD_SIZE" || printf "An error occured while trying to run the client. Please try again\n" && exit
		done
	done
done
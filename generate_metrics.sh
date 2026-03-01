#!/bin/bash

printf "Please enter the Username to connect via ssh\n"

read USERNAME

while [ -z "$USERNAME" ]
do
	printf "Please enter a non-empty username!\n"
	read USERNAME
done


printf "Please enter the ilab server that you would like to connect to for your tcp/udp server\n"
printf "e.g. ilab, java, kill\n\n"

SERVER=""

read SERVER_SERVER

while [ -z "$SERVER_SERVER" ]
do
	printf "Please enter a non-empty server name\n"
	read SERVER_SERVER
done

printf "Server for tcp/udp server chosen: %s" "$SERVER_SERVER\n"

printf "Please enter the ilab server that you would like to connect to for your tcp/udp client(s)\n"
printf "e.g. ilab, java, kill\n\n"

read CLIENT_SERVER

while [ -z "$CLIENT_SERVER" ]
do
	printf "Please enter a non-emtpy client name\n"
	read CLIENT_SERVER
done

printf "Server for tcp/udp clients(s) chosen: %s\n" "$CLIENT_SERVER"

SERVER_SERVER_NAME="$SERVER_SERVER.cs.rutgers.edu"
CLIENT_SERVER_NAME="$CLIENT_SERVER.cs.rutgers.edu"

printf "Connecting to server %s as user %s\n" "$SERVER_SERVER_NAME" "$USERNAME"

sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "mkdir -p ~/python-tcp-edp/results && rm -f ~/python-tcp-edp/results/* && touch ~/python-tcp-edp/results/results.json" || printf "An error occured while trying to create server/client directory. Please try again\n" && exit

sshpass -f .env scp -o StrictKeyChecking=no ./server.py "$USERNAME@$SERVER_SERVER_NAME:~/python-tcp-udp/server.py" || printf "An error occured trying to transfer the server file to the ilab. Please try again\n" && exit
sshpass -f .env scp -o StrictKeyChecking=no ./client.py "$USERNAME@$SERVER_SERVER_NAME:~/python-tcp-udp/client.py" || printf "An error occured trying to transfer the client file to the ilab. Please try again\n" && exit

# For Each loop that iterates over 
for PROTOCOL in "tcp" "udp"
do
	for NUM_OF_CLIENTS in 1 10 100 1000
	do
		for PAYLOAD_SIZE in 64 512 1024 4096 8192
		do
			printf "Running %s server with %d clients and payload size of %d bytes\n" "$PROTOCOL" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE"
			sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "cd ~/python-tcp-udp && python3 server.py --proto $PROTOCOL --port 60000 --log results/results.json --requests 100 --clients $NUM_OF_CLIENTS --payload-bytes $PAYLOAD_SIZE" || printf "An error occured while trying to run the server. Please try again\n" && exit
			sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "cd ~/python-tcp-udp && python3 client.py --proto $PROTOCOL --host $SERVER_SERVER_NAME --port 60000 --log results/results.json --requests 100 --clients $NUM_OF_CLIENTS --payload-bytes $PAYLOAD_SIZE" || printf "An error occured while trying to run the client. Please try again\n" && exit
		done
	done
done
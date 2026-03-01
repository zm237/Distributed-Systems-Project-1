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

# Copy the server/client runner script to the local machine so that we can run it on the server

printf "Connecting to server %s as user %s\n" "$SERVER_SERVER_NAME" "$USERNAME"

# || printf "An error occured while trying to create server/client directory. Please try again\n" && exit

rm -f results/results.json
sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "rm -f client.py server.py" || (printf "An error occured while trying to create server/client directory on the server. Please try again\n" && exit)

sshpass -f .env scp -o StrictHostKeyChecking=no ./server.py "$USERNAME@$SERVER_SERVER_NAME:~" || (printf "An error occured trying to transfer the server file to the ilab. Please try again\n" && exit)
sshpass -f .env scp -o StrictHostKeyChecking=no ./client.py "$USERNAME@$SERVER_SERVER_NAME:~" || (printf "An error occured trying to transfer the client file to the ilab. Please try again\n" && exit)
sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "rm -f ~/results.json || touch ~/results.json" || (printf "An error occured while trying to remove the old results file from the server. Please try again\n" && exit)

# Run the server/client runner script on the server to execute the experiments and generate the results

LOG="/common/home/$USERNAME/results.json"
PORT=62000

# Start servers in background and give them time to listen
sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" 'bash -s' "$SERVER_SERVER_NAME" "$LOG" "$PORT" < ./server_runner.sh &
SERVER_PID=$!

printf "Servers starting on %s...\n" "$SERVER_SERVER_NAME"
sleep 5

# Now start clients
sshpass -f .env ssh "$USERNAME@$CLIENT_SERVER_NAME" 'bash -s' "$SERVER_SERVER_NAME" "$LOG" "$PORT" < ./client_runner.sh || (printf "An error occured while trying to run the client runner script. Please try again\n" && exit)

printf "Clients finished. Waiting for servers to complete...\n"
wait $SERVER_PID

printf "All experiments completed.\n"

printf "Transferring results file from server to local machine...\n"

sshpass -f .env scp -o StrictHostKeyChecking=no "$USERNAME@$SERVER_SERVER_NAME:$LOG" ./results/results.json || (printf "An error occured while trying to transfer the results file from the server. Please try again\n" && exit)

printf "Creating graphs from results...\n"


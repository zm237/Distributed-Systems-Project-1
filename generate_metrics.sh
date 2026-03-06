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

rm -rf results/
sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "rm -f client.py server.py" || (printf "An error occured while trying to create server/client directory on the server. Please try again\n" && exit)

sshpass -f .env scp -o StrictHostKeyChecking=no ./server.py "$USERNAME@$SERVER_SERVER_NAME:~" || (printf "An error occured trying to transfer the server file to the ilab. Please try again\n" && exit)
sshpass -f .env scp -o StrictHostKeyChecking=no ./client.py "$USERNAME@$SERVER_SERVER_NAME:~" || (printf "An error occured trying to transfer the client file to the ilab. Please try again\n" && exit)
sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "rm -f ~/results.json || touch ~/results.json" || (printf "An error occured while trying to remove the old results file from the server. Please try again\n" && exit)

# Run the server/client runner script on the server to execute the experiments and generate the results

LOG="/common/home/$USERNAME/results.json"
PORT=4300

run_experiment() {
    local PROTO=$1
    local NUM_OF_CLIENTS=$2
    local PAYLOAD_SIZE=$3
    local CURRENT_PORT=$4
    
    # printf "Running %s experiment: %d clients, %d bytes payload, port %d\n" "$PROTO" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE" "$CURRENT_PORT"
    
    # Start server in background on server machine
    sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "python3 server.py --proto $PROTO --port $CURRENT_PORT --log $LOG --requests 100 --clients $NUM_OF_CLIENTS --payload-bytes $PAYLOAD_SIZE" &
    SERVER_PID=$!
    
    # Give server time to start listening
    sleep 2
    
    # Run client on client machine (this will block until complete)
    sshpass -f .env ssh "$USERNAME@$CLIENT_SERVER_NAME" \
        "python3 client.py --proto $PROTO --host $SERVER_SERVER_NAME --port $CURRENT_PORT --log $LOG --requests 100 --clients $NUM_OF_CLIENTS --payload-bytes $PAYLOAD_SIZE" || {
        printf "Error running client for %s with %d clients and %d bytes\n" "$PROTO" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE"
        kill $SERVER_PID 2>/dev/null
        return 1
    }
    
    # Wait for server to complete
    wait $SERVER_PID
    
    # printf "Completed %s experiment: %d clients, %d bytes payload\n\n" "$PROTO" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE"
}

# Run TCP experiments sequentially
printf "\nStarting TCP Experiments\n\n"

for NUM_OF_CLIENTS in 1 10 100 300
do
    for PAYLOAD_SIZE in 64 512 1024 4096 8192
    do
        run_experiment "tcp" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE" "$PORT"
        PORT=$((PORT + 1))
    done
done

printf "\nTCP Experiments Complete\n\n"

# Run UDP experiments sequentially
printf "\nStarting UDP Experiments\n\n"

for NUM_OF_CLIENTS in 1 10 100 300
do
    for PAYLOAD_SIZE in 64 512 1024 4096 8192
    do
        run_experiment "udp" "$NUM_OF_CLIENTS" "$PAYLOAD_SIZE" "$PORT"
        PORT=$((PORT + 1))
    done
done


printf "All experiments completed.\n"

printf "Transferring results file from server to local machine...\n"

mkdir results

sshpass -f .env scp -o StrictHostKeyChecking=no "$USERNAME@$SERVER_SERVER_NAME:$LOG" ./results/results.json || (printf "An error occured while trying to transfer the results file from the server. Please try again\n" && exit)

printf "Creating graphs from results...\n"

python3 create_graphs.py || (printf "An error occured while trying to create graphs from the results. Please try again\n" && exit)


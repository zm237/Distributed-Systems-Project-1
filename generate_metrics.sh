#!/bin/sh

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

printf " Please enter the ilab server that you would like to connect to for your tcp/udp client(s)\n"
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

sshpass -f .env ssh "$USERNAME@$SERVER_SERVER_NAME" "mkdir ~/python-tcp-edp" || printf "An error occured while trying to create server/client directory. Please try again\n" && exit

sshpass -f .env scp -o StrictKeyChecking=no ./server.py "$USERNAME@$SERVER_SERVER_NAME:~/python-tcp-udp/server.py" || printf "An error occured trying to transfer the server file to the ilab. Please try again\n" && exit
sshpass -f .env scp -o StrictKeyChecking=no ./server.py "$USERNAME@$SERVER_SERVER_NAME:~/python-tcp-udp/client.py" || printf "An error occured trying to transfer the client file to the ilab. Please try again\n" && exit


#!/bin/sh

printf "Please enter the Username to connect via ssh"

read USERNAME

while [ -z "$USERNAME" ]
do
	printf "Please enter a non-empty username!"
	read USERNAME
done


printf "Please enter the ilab server that you would like to connect to for your tcp/udp server"
printf "e.g. ilab, java, kill"

SERVER=""

read SERVER_SERVER

while [ -z "$SERVER_SERVER" ]
do
	printf "Please enter a non-empty server name"
	read SERVER_SERVER
done

printf "Server for tcp/udp server chosen: %s" "$SERVER_SERVER"

printf " Please enter the ilab server that you would like to connect to for your tcp/udp client(s)"
printf "e.g. ilab, java, kill"

read CLIENT_SERVER

while [ -z "$CLIENT_SERVER" ]
do
	printf "Please enter a non-emtpy client name"
	read CLIENT_SERVER
done

printf "Server for tcp/udp clients(s) chosen: %s" "$CLIENT_SERVER"

SERVER_SERVER_NAME="$SERVER_SERVER.cs.rutgers.edu"
CLIENT_SERVER_NAME="$CLIENT_SERVER.cs.rutgers.edu"

printf "Connecting to server %s as user %s" "$SERVER_SERVER_NAME" "$USERNAME"

ssh "$USERNAME@$SERVER_SERVER_NAME" "rm -rf /home/$USERNAME/python_tcp_udp && mkdir -p /home/$USERNAME/python_tcp_udp"

scp ./server.py ./client.py "$USERNAME"@"$SERVER_SERVER_NAME":"/home/$USERNAME/python_tcp_udp/"





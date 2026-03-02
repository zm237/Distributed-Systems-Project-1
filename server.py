#!/usr/bin/env python3
"""
TCP/UDP echo server boilerplate.
"""

import argparse
import json
import threading
import time
import socket
import concurrent.futures

BUFFER_SIZE = 20000

##### Suggested helper functions; feel free to modify as needed. #####
def now_wall() -> float:
    return time.time()


def now_mono() -> float:
    return time.monotonic()


def log_event(fp, event: dict):
    fp.write(json.dumps(event, sort_keys=True) + "\n")
    fp.flush()

def recv_exact(socket: socket, payload_size: int, udp: bool = False) -> bytearray:

    bytes_left: int = payload_size

    buffer = bytearray(0)

    while bytes_left > 0:

        data = socket.recv(bytes_left)

        buffer.extend(data)

        bytes_left -= len(data)

    return buffer       

def handle_tcp_client(client_socket: socket, client_info, num_of_messages: int, payload_bytes: int) -> None:
    """
    Handles TCP client

    First extracts bytes and then echos back to the client num_of_messages times before killing thread
    """

    with client_socket:
        
        client_connection_attempts = 0

        while client_connection_attempts < num_of_messages:

            data = recv_exact(client_socket, payload_bytes)
            
            # print(f'Received from client {client_info}, message: {len(data)} bytes')

            client_socket.sendall(data)

            # print(f'Echoed TCP message back to client {client_info} of size {len(data)} bytes')

            client_connection_attempts += 1


def handle_udp_client(server_socket: socket, data: bytes, client_info) -> None:
    """
    Handle UDP client

    Only handles sending of data back to the UDP client via the original server socket
    
    """

    # print(f'Received from client {client_info}, message: {len(data)} bytes')

    server_socket.sendto(data, client_info)

    # print(f'Echoed UDP message back to client {client_info} of size {len(data)} bytes')


##### Required functions to implement. Do not change signatures. #####
def run_tcp_server(bind: str, port: int, log_path: str,
                   payload_bytes: int, requests: int, clients: int) -> None:
    """Run the TCP server benchmark."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.settimeout(TIMEOUT)
        server_socket.bind((bind, port))
        server_socket.listen(clients)

        print(f'The server is now ready for incoming TCP connections and is listening on port {port}\n')

        accepted_clients = 0

        while accepted_clients < clients:
            try:
                conn, addr = server_socket.accept()
            except socket.timeout:
                print("Server is probably done accepting TCP clients, shutting down...")
                break
            else: 
                worker = threading.Thread(target=handle_tcp_client, args=(conn, addr, requests, payload_bytes))
                worker.start()

            # print(f'Handling TCP client {addr}')
            accepted_clients += 1



def run_udp_server(bind: str, port: int, log_path: str,
                   payload_bytes: int, requests: int, clients: int) -> None:
    """Run the UDP server benchmark."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_socket:
        server_socket.settimeout(TIMEOUT)
        server_socket.bind((bind, port))
        
        print(f'The server is now ready for incoming UDP connections and is listening on port {port}')

        messages_handled = 0
        total_messages = clients * requests # Since state is persisted

        while messages_handled < total_messages:
            try:
                data, addr = server_socket.recvfrom(payload_bytes)
            except socket.timeout:
                print("Server is probably done accepting UDP clients, shutting down...")
                break

            # print(f'Handling UDP client {addr}')

            handle_udp_client(server_socket, data, addr)
            messages_handled += 1
            


def parse_args() -> argparse.Namespace:
    """Parse CLI args.

    Required flags:
    - --proto tcp|udp
    - --bind
    - --port
    - --payload-bytes
    - --requests
    - --clients
    - --log
    """
    p = argparse.ArgumentParser(description="TCP/UDP echo server for benchmarking")
    p.add_argument("--proto", choices=["tcp", "udp"], required=True)
    p.add_argument("--bind", default="0.0.0.0")
    p.add_argument("--port", type=int, default=5001)
    p.add_argument("--payload-bytes", type=int, default=1)
    p.add_argument("--requests", type=int, default=1)
    p.add_argument("--clients", type=int, default=1)
    p.add_argument("--log", required=True)
    return p.parse_args()


def main() -> None:
    """Entry point."""
    args = parse_args()
    args_dict = vars(args)

    global TIMEOUT
    TIMEOUT = 60 # seconds

    if args_dict['proto'] == 'tcp':
        run_tcp_server(args_dict['bind'], 
                       args_dict['port'], 
                       args_dict['log'], 
                       args_dict['payload_bytes'], 
                       args_dict['requests'], 
                       args_dict['clients']
                       )
    else:
           run_udp_server(args_dict['bind'], 
                       args_dict['port'], 
                       args_dict['log'], 
                       args_dict['payload_bytes'], 
                       args_dict['requests'], 
                       args_dict['clients']
                       )

    print(f"{'TCP' if args_dict['proto'] == 'tcp' else 'UDP'} server is done handling clients, shutting down...")



if __name__ == "__main__":
    main()

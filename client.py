#!/usr/bin/env python3
"""
TCP/UDP echo client boilerplate.
"""
import argparse
import json
import threading
import time
import socket

BUFFER_SIZE = 20000

##### Suggested helper functions; feel free to modify as needed. #####
def now_wall() -> float:
    return time.time()


def now_mono() -> float:
    return time.monotonic()


def log_event(fp, event: dict):
    fp.write(json.dumps(event, sort_keys=True) + "\n")
    fp.flush()

def recv_exact(socket: socket, payload_size: int) -> bytearray:

    bytes_left: int = payload_size

    buffer = bytearray(0)

    while bytes_left > 0:

        data = socket.recv(bytes_left)

        buffer.extend(data)

        bytes_left -= len(data)

    return buffer        


def handle_tcp_server_connection(host: str, port: int, payload_bytes: int,
                                 requests: int, clients: int = 1) -> None:

    time_started = time.monotonic()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
        client_socket.settimeout(TIMEOUT)
        client_socket.connect((host, port))
        
        num_of_accepted_messages = 0

        while num_of_accepted_messages < requests:
            
            set_time = time.monotonic()

            byte_buffer = bytearray(payload_bytes)

            client_socket.sendall(byte_buffer)

            try:
                data = recv_exact(client_socket, payload_bytes)
            except socket.timeout:
                print(f'Timeout occurred while receiving TCP message from server {host} on port {port}')
                break

            if num_of_accepted_messages == 0:

                log_event(log, 
                  {
                        'event': 'server_connection_established',
                        'protocol': 'TCP',
                        'time-taken': time.monotonic() - time_started,
                        'payload-size': payload_bytes,
                  })

            log_event(log, 
                        {
                                'event': 'latency_measured',
                                'protocol': 'TCP',
                                'time-taken': time.monotonic() - set_time,
                                'payload-size': payload_bytes,
                                'num_of_clients': clients
                        })

            # print(f'Request {num_of_accepted_messages + 1}/{requests} from {host} on port {port}, received echoed data of size {len(data)} bytes')

            num_of_accepted_messages += 1


def handle_udp_server_connection(host: str, port: int, payload_bytes: int,
                                 requests: int, clients: int = 1) -> None:
    
    time_started = time.monotonic()

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
        client_socket.settimeout(TIMEOUT)
        
        echos_received = 0

        while echos_received < requests:
            buffer = bytes(payload_bytes)

            send_time = time.monotonic()

            client_socket.sendto(buffer, (host, port))

            # print(f'Sent UDP message to server {host} on port {port} of size {len(buffer)} bytes')
        
            try:
                data, addr = client_socket.recvfrom(payload_bytes)
            except socket.timeout:
                print(f'Timeout occurred while receiving UDP message from server {host} on port {port}')
                break

            log_event(log, 
                        {
                                'event': 'latency_measured',
                                'protocol': 'UDP',
                                'time-taken': time.monotonic() - send_time,
                                'payload-size': payload_bytes,
                                'num_of_clients': clients
                        })

            # Similar metric to three-way handshake
            if echos_received == 0:

                 log_event(log, 
                  {
                        'event': 'server_connection_established',
                        'protocol': 'UDP',
                        'time-taken': time.monotonic() - time_started,
                        'payload-size': payload_bytes,
                  })

            # print(f'Request {echos_received + 1}/{requests} from {host} on port {port}, received echoed data of size {len(data)} bytes')

            echos_received += 1

##### Required functions to implement. Do not change signatures. #####
def run_tcp_client(host: str, port: int, log_path: str,
                   payload_bytes: int, requests: int, clients: int) -> None:
    """Run the TCP client benchmark."""
    
    workers = []

    for i in range(clients):
        worker = threading.Thread(target=handle_tcp_server_connection, args=(host, port, payload_bytes, requests, clients))
        workers.append(worker)
    
    job_start_time = time.monotonic()

    for worker in workers:
        worker.start()

    print(f'Created {clients} TCP thread client(s) to participate with server {host} on port {port}')

    for worker in workers:
        worker.join()

    print(f'All TCP client threads have completed their requests to server {host} on port {port}')

    log_event(log, 
                  {
                        'event': 'job_completed',
                        'protocol': 'TCP',
                        'time-taken': time.monotonic() - job_start_time,
                        'num_of_clients': clients,
                        'num_of_requests': requests,
                        'payload-size': payload_bytes,
                  })

        
def run_udp_client(host: str, port: int, log_path: str,
                   payload_bytes: int, requests: int, clients: int) -> None:
    """Run the UDP client benchmark."""
    

    workers = []

    for _ in range(clients):
        worker = threading.Thread(target=handle_udp_server_connection, args=(host, port, payload_bytes, requests, clients))
        workers.append(worker)

    job_start_time = time.monotonic()

    for worker in workers:
        worker.start()

    print(f'Created {clients} UDP thread client(s) to participate with server {host} on port {port}')

    for worker in workers:
        worker.join()

    print(f'All UDP client threads have completed their requests to server {host} on port {port}')

    log_event(log, 
                  {
                        'event': 'job_completed',
                        'protocol': 'UDP',
                        'time-taken': time.monotonic() - job_start_time,
                        'num_of_clients': clients,
                        'num_of_requests': requests,
                        'payload-size': payload_bytes,
                  })

def parse_args() -> argparse.Namespace:
    """Parse CLI args.

    Required flags:
    - --proto tcp|udp
    - --host
    - --port
    - --payload-bytes
    - --requests
    - --clients
    - --log
    """
    p = argparse.ArgumentParser(description="TCP/UDP echo client for benchmarking")
    p.add_argument("--proto", choices=["tcp", "udp"], required=True)
    p.add_argument("--host", required=True)
    p.add_argument("--port", type=int, default=5001)
    p.add_argument("--payload-bytes", type=int, default=64)
    p.add_argument("--requests", type=int, default=1)
    p.add_argument("--clients", type=int, default=1)
    p.add_argument("--log", type=str, required=True)
    return p.parse_args()


def main() -> None:
    """Entry point."""
    args = parse_args()
    args_dict = vars(args)

    global log
    log = open(args_dict['log'], 'a')

    global TIMEOUT
    TIMEOUT = 15 # seconds
    

    if args_dict['proto'] == 'tcp':
        run_tcp_client(args_dict['host'], 
                       args_dict['port'], 
                       args_dict['log'], 
                       args_dict['payload_bytes'], 
                       args_dict['requests'], 
                       args_dict['clients']
                       )
    else:
           run_udp_client(args_dict['host'], 
                       args_dict['port'], 
                       args_dict['log'], 
                       args_dict['payload_bytes'], 
                       args_dict['requests'], 
                       args_dict['clients']
                       )
           
    log.close()


if __name__ == "__main__":
    main()

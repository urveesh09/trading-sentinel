"""Process-local network guard;never changes host firewall or live services."""
import socket

def denied(*args,**kwargs):
    raise RuntimeError('Offline research35:network connection forbidden')

socket.socket.connect=denied
socket.socket.connect_ex=denied
socket.create_connection=denied
socket.getaddrinfo=denied

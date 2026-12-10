import socket

print("Hostname: ", socket.gethostname())
print("IP Address: ", socket.gethostbyname(socket.gethostname()))

from multiprocessing import Pool

def sqr(x):
    return x * x 

if __name__ == "__main__":
    nums = [1,2,3,4]
    with Pool(4) as p:
        res = p.map(sqr, nums)

    print(f"Input = {nums}")
    print(f"Output = {res}")
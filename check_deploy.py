# Score 1 photo on a running Photo Critique and print the critique to check the deployment works.
import sys
import time
from gradio_client import Client, handle_file

url, image = sys.argv[1], sys.argv[2]
client = Client(url, verbose=False)
start = time.time()
critique, status = client.predict(
    handle_file(image), "Composition & Design", 0.0, 0.9, api_name="/critique"
)
print(f"took {time.time() - start:.1f}s\n{critique}\n{status}")

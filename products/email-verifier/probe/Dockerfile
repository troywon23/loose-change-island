FROM apify/actor-python:3.12
RUN pip install --no-cache-dir dnspython
COPY . ./
CMD ["python3", "-u", "main.py"]

FROM python:3.10-slim-buster

USER root
# sets up work directory
WORKDIR /usr/src/app

RUN chown -R root:root ./
RUN chmod 755 ./

COPY requirements.txt ./

# installs third party libraries used in project
RUN pip install --no-cache-dir -r requirements.txt

ADD ./src/ ./src/
ADD ./commons/ ./commons/
# sets python path
ENV PYTHONPATH "/usr/src/app"
# Common code which resides in commons directory. It is being used in all the containers.
# Before building the container we are copying the common code inside the container
cp -R ../../commons/ ./commons/
docker build --platform=linux/amd64 -t $1:latest .

# After building the container, commons folder is removed.
rm -r ./commons/

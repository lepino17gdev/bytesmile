docker-compose down
timeout 5
cd data
RMDIR /S /Q "db"
cd ..
timeout 5
docker-compose up --build
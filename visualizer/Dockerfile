FROM node:18-alpine

WORKDIR /app/visualizer

COPY package*.json ./

RUN npm install

COPY server.js .
COPY ui/ ./ui/

EXPOSE 3000

CMD ["node", "server.js"]
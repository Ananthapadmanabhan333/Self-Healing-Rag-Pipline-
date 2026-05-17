FROM node:18-alpine AS base

# Install dependencies only when needed
WORKDIR /frontend

# Install package manifests
COPY package.json ./
RUN npm install

# Copy application source code
COPY . .

# Build Next.js application
RUN npm run build

# Expose Next.js server port
EXPOSE 3000

# Start Next.js production server
CMD ["npm", "run", "start"]

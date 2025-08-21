#!/bin/bash

# RAG Chatbot Setup Script
# This script helps set up the RAG chatbot application

set -e

echo "🚀 RAG Chatbot Setup Script"
echo "=============================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "ℹ️  $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        echo "Visit: https://docs.docker.com/get-docker/"
        exit 1
    fi
    print_success "Docker is installed"
}

# Check if Docker Compose is installed
check_docker_compose() {
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        echo "Visit: https://docs.docker.com/compose/install/"
        exit 1
    fi
    print_success "Docker Compose is installed"
}

# Create .env file from template
setup_env_file() {
    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            cp .env.example .env
            print_warning ".env file created from template. Please edit it with your AWS credentials."
            print_info "Required variables:"
            echo "  - AWS_ACCESS_KEY_ID"
            echo "  - AWS_SECRET_ACCESS_KEY"
            echo "  - AWS_DEFAULT_REGION"
        else
            print_error ".env.example file not found"
            exit 1
        fi
    else
        print_success ".env file already exists"
    fi
}

# Validate .env file
validate_env_file() {
    if [ ! -f ".env" ]; then
        print_error ".env file not found"
        return 1
    fi

    # Check for required variables
    required_vars=("AWS_ACCESS_KEY_ID" "AWS_SECRET_ACCESS_KEY" "AWS_DEFAULT_REGION")
    missing_vars=()

    for var in "${required_vars[@]}"; do
        if ! grep -q "^${var}=" .env || grep -q "^${var}=.*_here" .env; then
            missing_vars+=("$var")
        fi
    done

    if [ ${#missing_vars[@]} -gt 0 ]; then
        print_error "Missing or incomplete environment variables:"
        for var in "${missing_vars[@]}"; do
            echo "  - $var"
        done
        print_info "Please edit .env file and set proper values"
        return 1
    fi

    print_success "Environment variables are configured"
}

# Build Docker images
build_images() {
    print_info "Building Docker images..."
    docker-compose build
    print_success "Docker images built successfully"
}

# Start services
start_services() {
    print_info "Starting services..."
    docker-compose up -d
    print_success "Services started successfully"
}

# Check service health
check_health() {
    print_info "Checking service health..."
    
    # Wait for services to start
    sleep 10
    
    # Check backend
    max_attempts=30
    attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -f http://localhost:8000/health &> /dev/null; then
            print_success "Backend is healthy"
            break
        fi
        ((attempt++))
        if [ $attempt -eq $max_attempts ]; then
            print_error "Backend health check failed"
            docker-compose logs backend
            return 1
        fi
        sleep 2
    done
    
    # Check frontend
    attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -f http://localhost:8501/_stcore/health &> /dev/null; then
            print_success "Frontend is healthy"
            break
        fi
        ((attempt++))
        if [ $attempt -eq $max_attempts ]; then
            print_warning "Frontend health check failed, but it might still be starting"
            break
        fi
        sleep 2
    done
}

# Show access information
show_access_info() {
    echo ""
    echo "🎉 Setup completed successfully!"
    echo "================================"
    echo ""
    echo "Access your RAG Chatbot:"
    echo "  🌐 Frontend (Streamlit): http://localhost:8501"
    echo "  🔧 Backend API: http://localhost:8000"
    echo "  📖 API Documentation: http://localhost:8000/docs"
    echo ""
    echo "Useful commands:"
    echo "  📊 View logs: docker-compose logs -f"
    echo "  🛑 Stop services: docker-compose down"
    echo "  🔄 Restart services: docker-compose restart"
    echo "  🧹 Clean up: docker-compose down -v --rmi all"
    echo ""
}

# Initialize knowledge base
init_knowledge_base() {
    print_info "Initializing knowledge base..."
    docker-compose exec backend python -m app.init_knowledge_base
    if [ $? -eq 0 ]; then
        print_success "Knowledge base initialized successfully"
    else
        print_warning "Knowledge base initialization completed with warnings"
    fi
}

# Main setup process
main() {
    echo "Starting setup process..."
    echo ""
    
    # Check prerequisites
    check_docker
    check_docker_compose
    
    # Setup environment
    setup_env_file
    
    # Validate environment (allow to continue with warning)
    if ! validate_env_file; then
        print_warning "Environment validation failed. You can continue but the application may not work properly."
        read -p "Continue anyway? (y/N): " -n 1 -r
        echo ""
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_info "Setup cancelled. Please fix the .env file and run again."
            exit 1
        fi
    fi
    
    # Build and start services
    build_images
    start_services
    check_health
    
    # Initialize knowledge base
    init_knowledge_base
    
    # Show success message
    show_access_info
}

# Command line options
case "${1:-setup}" in
    setup)
        main
        ;;
    build)
        build_images
        ;;
    start)
        start_services
        check_health
        ;;
    stop)
        print_info "Stopping services..."
        docker-compose down
        print_success "Services stopped"
        ;;
    restart)
        print_info "Restarting services..."
        docker-compose restart
        check_health
        ;;
    logs)
        docker-compose logs -f
        ;;
    clean)
        print_info "Cleaning up..."
        docker-compose down -v --rmi all
        print_success "Cleanup completed"
        ;;
    init-kb)
        init_knowledge_base
        ;;
    *)
        echo "Usage: $0 {setup|build|start|stop|restart|logs|clean|init-kb}"
        echo ""
        echo "Commands:"
        echo "  setup    - Full setup (default)"
        echo "  build    - Build Docker images only"
        echo "  start    - Start services"
        echo "  stop     - Stop services"
        echo "  restart  - Restart services"
        echo "  logs     - View logs"
        echo "  clean    - Clean up everything"
        echo "  init-kb  - Initialize knowledge base"
        exit 1
        ;;
esac
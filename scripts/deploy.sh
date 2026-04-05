#!/bin/bash

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
check_command() {
    if ! command -v $1 &> /dev/null; then
        log_error "$1 未安装，请先安装 $1"
        exit 1
    fi
}

# 检查Docker和Docker Compose
check_docker() {
    check_command docker
    check_command docker-compose
    log_info "Docker 和 Docker Compose 已安装"
}

# 生成随机密钥
generate_secret_key() {
    if [ ! -f .env ]; then
        log_info "生成 .env 文件..."
        cat > .env << EOF
# 应用配置
SECRET_KEY=$(openssl rand -hex 32)
DEBUG=false

# 数据库配置
POSTGRES_DB=campus_network
POSTGRES_USER=admin
POSTGRES_PASSWORD=admin123

# Redis配置
REDIS_PASSWORD=

# 邮箱配置（可选）
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
EMAIL_FROM=
EOF
        log_info ".env 文件已生成"
    else
        log_info ".env 文件已存在，跳过生成"
    fi
}

# 构建镜像
build_images() {
    log_info "开始构建 Docker 镜像..."
    docker-compose build
    log_info "Docker 镜像构建完成"
}

# 启动服务
start_services() {
    log_info "启动服务..."
    docker-compose up -d
    log_info "服务启动完成"

    # 等待服务就绪
    log_info "等待服务就绪..."
    sleep 10

    # 检查服务状态
    check_services
}

# 检查服务状态
check_services() {
    log_info "检查服务状态..."

    services=("postgres" "redis" "backend" "frontend" "nginx")

    for service in "${services[@]}"; do
        if docker-compose ps | grep -q "$service.*Up"; then
            log_info "$service 服务运行正常"
        else
            log_error "$service 服务启动失败"
            docker-compose logs "$service"
            exit 1
        fi
    done
}

# 停止服务
stop_services() {
    log_info "停止服务..."
    docker-compose down
    log_info "服务已停止"
}

# 重启服务
restart_services() {
    log_info "重启服务..."
    docker-compose restart
    log_info "服务重启完成"
}

# 查看日志
view_logs() {
    service=$1
    if [ -z "$service" ]; then
        docker-compose logs -f
    else
        docker-compose logs -f "$service"
    fi
}

# 备份数据库
backup_database() {
    timestamp=$(date +%Y%m%d_%H%M%S)
    backup_file="backup_${timestamp}.sql"

    log_info "备份数据库到 $backup_file..."

    docker-compose exec postgres pg_dump -U admin campus_network > "$backup_file"

    if [ $? -eq 0 ]; then
        log_info "数据库备份成功: $backup_file"
    else
        log_error "数据库备份失败"
    fi
}

# 恢复数据库
restore_database() {
    backup_file=$1

    if [ -z "$backup_file" ]; then
        log_error "请指定备份文件"
        exit 1
    fi

    if [ ! -f "$backup_file" ]; then
        log_error "备份文件不存在: $backup_file"
        exit 1
    fi

    log_info "从 $backup_file 恢复数据库..."

    # 停止后端服务
    docker-compose stop backend

    # 恢复数据库
    docker-compose exec -T postgres psql -U admin -d campus_network < "$backup_file"

    if [ $? -eq 0 ]; then
        log_info "数据库恢复成功"
        # 启动后端服务
        docker-compose start backend
    else
        log_error "数据库恢复失败"
        docker-compose start backend
        exit 1
    fi
}

# 显示帮助
show_help() {
    cat << EOF
校园网登录系统部署脚本

用法: $0 [命令]

命令:
  deploy      部署整个系统（默认）
  start       启动服务
  stop        停止服务
  restart     重启服务
  build       构建镜像
  logs [服务] 查看日志
  backup      备份数据库
  restore <文件> 恢复数据库
  status      检查服务状态
  help        显示此帮助信息

示例:
  $0 deploy     # 部署整个系统
  $0 logs       # 查看所有日志
  $0 logs backend  # 查看后端日志
  $0 backup     # 备份数据库
  $0 restore backup_20240101_120000.sql  # 恢复数据库
EOF
}

# 主函数
main() {
    command=${1:-deploy}

    case $command in
        deploy)
            check_docker
            generate_secret_key
            build_images
            start_services
            ;;
        start)
            start_services
            ;;
        stop)
            stop_services
            ;;
        restart)
            restart_services
            ;;
        build)
            build_images
            ;;
        logs)
            view_logs "$2"
            ;;
        backup)
            backup_database
            ;;
        restore)
            restore_database "$2"
            ;;
        status)
            check_services
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            log_error "未知命令: $command"
            show_help
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"
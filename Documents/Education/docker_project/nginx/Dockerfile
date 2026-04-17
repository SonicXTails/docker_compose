# Базовый образ — официальный Nginx (alpine = минимальная версия на базе Alpine Linux)
FROM nginx:alpine

# Удаляем дефолтную страницу nginx
RUN rm -rf /usr/share/nginx/html/*

# Копируем файлы нашего сайта в папку, откуда nginx раздаёт статику
COPY ../site /usr/share/nginx/html

# Копируем конфигурацию nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Nginx слушает 80 порт
EXPOSE 80

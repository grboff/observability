todo: vagranfile или cloudinit
АТЕНСИОН! РАБОЧИЙ ФАЙЛ  БРЕДНИ НЕ ИСНРУКЦИЯ(пока что)
#app 01 
Шаг 1
	1.	Обновить систему.
    sudo apt update && sudo apt upgrade -y
	2.	Установить Docker (официальный репозиторий).
	3.	Запустить Docker и убедиться, что он работает (docker run hello-world).
	4.	Добавить пользователя в группу docker, чтобы не дергать sudo при работе с контейнерами.

Что должно произойти / как проверить
	•	docker run --rm hello-world должен вывести приветствие от контейнера — значит Docker работает.
	•	systemctl status docker покажет active (running).
Шаг 2
Dockerfile для HotROD - демо-приложение, созданное разработчиками Jaeger (системы распределённого трейсинга)
Собери образ и запусти контейнер
curl localhost:8080

для чего нам хотрод?
1. Трейсы
в дальнейшем подключим темпо чтобы:
	видеть путь запроса через все сервисы;
	•	измерять, где узкое место (например, route отвечает 500 мс, а остальные 5 мс);
	•	делать «корреляцию»: кликнув по алерту или метрике, сразу переходить к конкретному трейсу.

2. Метрики
	•	сколько запросов было за минуту;
	•	среднюю латентность;
	•	процент ошибок (HTTP 500/400).

3. Логи
При каждом запросе HotROD пишет логи в stdout.
Когда мы подключим Loki, эти логи:
	•	будут централизованно собираться;
	•	можно будет фильтровать по trace ID;
	•	а в Grafana видеть логи и трейсы в одной панели (например, ошибка + ссылка на конкретный trace)
единый контур наблюдения:
Источник - Система - Что показывает
Метрики - Prometheus - нагрузка, latency, ошибки
Логи - Loki - подробные сообщения
Трейсы - Tempo - путь запроса через сервисы
Визуализация - Grafana - всё вместе, с алертами и дашбордами

Шаг 3 

Что такое reverse proxy (и чем он отличается от обычного proxy)

Если упростить:
	•	Обычный proxy (forward proxy) — стоит перед клиентом и «ходит в интернет от его имени».
→ Пример: корпоративный прокси, через который браузеры выходят в интернет.
	•	Reverse proxy — стоит перед сервером(ами) и принимает трафик от пользователей, а потом проксирует его к внутренним сервисам.
→ То есть пользователь общается только с прокси, а не напрямую с backend’ами.

  ## нам зачем? не бегать по разным портам в дальнейшем. + в дальнейшем повешу сертификат +  балансер

1. Устанавливаем Nginx
2. Настраиваем proxy для HotROD


## проверить:
 Проверь, пожалуйста:
	1.	nginx без ошибок
	2.	запросы в hotrod_access.log, когда открываешь страницу HotROD?

Шаг 4 
┌──────────────┐
│  Prometheus  │  ← собирает метрики
└──────┬───────┘
       │
       ▼
┌──────────────┐   ┌───────────--─┐
│  app01:9100  │ ← │ node_exporter│  ← системные метрики бубунты
└──────────────┘   └────────────--┘
┌──────────────┐
│  hotrod:8080 │ ← свои метрики
└──────────────┘
┌──────────────┐
│  nginx       │ ← метрики через Alloy или exporter
└──────────────┘

на prom01 устанавливаем прометеус 
global:
  scrape_interval: 15s 

scrape_configs:
  # Сам Prometheus
  - job_name: "prometheus"
    static_configs:
      - targets: ["localhost:9090"]
теперь он будет скрейпить сам себя 

запуск 
cd /opt/prometheus
./prometheus --config.file=prometheus.yml &

скачать
cd /opt
sudo wget https://github.com/prometheus/prometheus/releases/download/v3.7.3/prometheus-3.7.3.linux-amd64.tar.gz
sudo tar -xzf prometheus-3.7.3.linux-amd64.tar.gz
sudo mv prometheus-3.7.3.linux-amd64 prometheus
cd prometheus
./prometheus --version


настройка 


Шаг 5 сбор метрик с Nginx на app01
Устанавливаем nginx-exporter 

Запускаем контейнер экспортера:
sudo docker run -d --name nginx-exporter \
  -p 9113:9113 \
  nginx/nginx-prometheus-exporter:1.5.1 \
  --nginx.scrape-uri=http://host.docker.internal/nginx_status

  	•	Должны отображаться метрики типа nginx_connections_active и nginx_http_requests_total.


На prom01, в prometheus.yml
scrape_configs:
  - job_name: 'nginx_app01'
    static_configs:
      - targets: ['<IP_app01>:9113']
  

  !!если в ui  только один job 
  sudo systemctl status prometheus
  ExecStart=/opt/prometheus/prometheus --config.file=/opt/prometheus/prometheus.yml
  проверяем указанный конфиг 

Unable to start web listener err="listen tcp 0.0.0.0:9090: bind: address already in use"
убиваем процесс 

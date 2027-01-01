DC = docker compose

.PHONY: up down restart build ps logs migrate test bash sub

up:
	$(DC) up -d

down:
	$(DC) down

restart: down up

build:
	$(DC) up -d --build

ps:
	$(DC) ps

# усі логи: make logs; один сервіс: make logs s=mosquitto
logs:
	$(DC) logs -f --tail=50 $(s)

migrate:
	$(DC) exec app php artisan migrate

test:
	$(DC) exec app php artisan test

bash:
	$(DC) exec app bash

# слухати MQTT, пароль користувача backend запитається
sub:
	@printf "Пароль backend: "; stty -echo; read p; stty echo; echo; \
	$(DC) exec mosquitto mosquitto_sub -u backend -P "$$p" -t "lab/#" -v

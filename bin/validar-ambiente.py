#!/usr/bin/env python3
"""Validacao estrutural do ambiente Docker, sem precisar do daemon.

Confere se docker-compose.yml, Dockerfile, nginx, .env.example e o
healthcheck PHP estao consistentes entre si.
"""
import pathlib
import re
import sys

import yaml

RAIZ = pathlib.Path(__file__).resolve().parent.parent
falhas = []


def checar(nome, condicao):
    print(f"{'OK  ' if condicao else 'FALHA'} {nome}")
    if not condicao:
        falhas.append(nome)


compose = yaml.safe_load((RAIZ / "docker-compose.yml").read_text())
servicos = compose["services"]
checar("compose tem app, nginx e mysql", set(servicos) == {"app", "nginx", "mysql"})
checar("app constroi do Dockerfile", servicos["app"]["build"]["dockerfile"] == "Dockerfile")
checar("nginx publica porta 80", any(str(p).endswith(":80") for p in servicos["nginx"]["ports"]))
checar("mysql tem volume nomeado", "mysql-data" in compose["volumes"])
checar("mysql tem healthcheck", "healthcheck" in servicos["mysql"])
checar(
    "app espera mysql saudavel",
    servicos["app"]["depends_on"]["mysql"]["condition"] == "service_healthy",
)

dockerfile = (RAIZ / "Dockerfile").read_text()
checar("Dockerfile usa php:8.3-fpm", "FROM php:8.3-fpm" in dockerfile)
checar("Dockerfile instala pdo_mysql", "pdo_mysql" in dockerfile)

nginx = (RAIZ / "docker/nginx/default.conf").read_text()
checar("nginx repassa PHP para app:9000", "fastcgi_pass app:9000" in nginx)
checar("nginx serve public/", "root /var/www/html/public" in nginx)

env_example = (RAIZ / ".env.example").read_text()
vars_env = set(re.findall(r"^([A-Z_]+)=", env_example, re.M))
vars_compose = set(re.findall(r"\$\{([A-Z_]+)", (RAIZ / "docker-compose.yml").read_text()))
checar("toda variavel do compose esta no .env.example", vars_compose <= vars_env)

healthcheck = (RAIZ / "src/healthcheck.php").read_text()
vars_php = set(re.findall(r"getenv\('([A-Z_]+)'\)", healthcheck))
checar("healthcheck le DB_HOST/DB_PORT/DB_NAME/DB_USER/DB_PASSWORD",
       vars_php == {"DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"})
checar("healthcheck conecta via PDO mysql", "new PDO" in healthcheck and "mysql:host=" in healthcheck)

dockerignore = (RAIZ / ".dockerignore").read_text()
checar(".dockerignore exclui .env", ".env" in dockerignore.splitlines())

print()
if falhas:
    print(f"RESULTADO: {len(falhas)} falha(s): {', '.join(falhas)}")
    sys.exit(1)
print("RESULTADO: todas as verificacoes passaram")

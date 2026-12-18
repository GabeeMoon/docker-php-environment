# Projeto de teste: Docker para ambiente PHP

Ambiente de desenvolvimento PHP completo com Docker: PHP-FPM, Nginx e MySQL
subindo com um comando, sem instalar PHP ou MySQL na máquina.

## Como subir

```bash
cp .env.example .env
docker compose up -d --build
curl http://localhost:8080
```

Resposta esperada do healthcheck, com o banco no ar:

```json
{
    "status": "ok",
    "php": "8.3.x",
    "database": "conectado",
    "mysql_version": "8.4.x"
}
```

Para derrubar: `docker compose down`. Para apagar também os dados do banco:
`docker compose down -v`.

## O que cada serviço faz

- **app**: imagem construída do `Dockerfile`, com PHP 8.3-FPM e as extensões
  `pdo_mysql`, `opcache` e `redis`. É onde o código PHP roda.
- **nginx**: recebe as requisições HTTP na porta 8080, serve os arquivos de
  `public/` e repassa os `.php` para o PHP-FPM do serviço `app` via FastCGI.
- **mysql**: MySQL 8.4 com volume nomeado para os dados sobreviverem ao
  restart dos containers e healthcheck para a aplicação só subir depois que
  o banco estiver aceitando conexão.

A aplicação é mínima de propósito: `public/index.php` chama
`src/healthcheck.php`, que conecta no MySQL via PDO usando variáveis de
ambiente (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`) e
retorna JSON com o status. Sem banco, retorna HTTP 503 com o detalhe do erro.

## Utilidade no dia a dia

- **Mesmo ambiente para todo o time**: versão de PHP, extensões e MySQL
  definidas no repositório, sem o clássico "na minha máquina funciona".
- **Onboarding rápido**: quem entra no projeto sobe tudo com um comando, sem
  instalar e configurar cada peça na mão.
- **Versão isolada por projeto**: um projeto em PHP 8.1 com MySQL 5.7 e outro
  em PHP 8.3 com MySQL 8.4 convivem na mesma máquina, sem conflito.
- **Ambiente descartável**: quebrou, derruba e sobe de novo limpo em segundos.

## Pontos de atenção

- **Segredo fora da imagem**: senha vai em variável de ambiente e no `.env`,
  que fica fora do Git e fora do build (`.dockerignore`). O `.env.example`
  mostra o formato, sem valor real.
- **Healthcheck antes da aplicação**: `depends_on` sozinho só garante a ordem
  de subida dos containers, não que o MySQL já aceita conexão. Por isso o
  serviço `mysql` tem healthcheck e o `app` usa `condition: service_healthy`.
- **Volumes**: o código é montado como volume para refletir alteração sem
  rebuild em desenvolvimento. Os dados do MySQL ficam em volume nomeado,
  senão somem a cada `docker compose down`.
- **Permissões**: arquivo criado dentro do container pode nascer com dono
  diferente do usuário da máquina. Em projeto real, vale alinhar o usuário do
  PHP-FPM com o do host.
- **Porta do banco exposta**: o MySQL é publicado na 3307 só para facilitar o
  acesso por cliente local em desenvolvimento. Em produção, banco não se
  expõe para fora da rede interna.

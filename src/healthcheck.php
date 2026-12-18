<?php

declare(strict_types=1);

/**
 * Healthcheck da aplicacao: testa a conexao com o MySQL via PDO
 * usando variaveis de ambiente, sem segredo no codigo.
 */
function healthcheck(): array
{
    $host = getenv('DB_HOST') ?: 'mysql';
    $port = getenv('DB_PORT') ?: '3306';
    $name = getenv('DB_NAME') ?: 'app_db';
    $user = getenv('DB_USER') ?: 'app_user';
    $password = getenv('DB_PASSWORD') ?: '';

    try {
        $pdo = new PDO(
            sprintf('mysql:host=%s;port=%s;dbname=%s;charset=utf8mb4', $host, $port, $name),
            $user,
            $password,
            [PDO::ATTR_TIMEOUT => 3, PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
        );
        $versao = $pdo->query('SELECT VERSION()')->fetchColumn();

        return [
            'status' => 'ok',
            'php' => PHP_VERSION,
            'database' => 'conectado',
            'mysql_version' => $versao,
        ];
    } catch (PDOException $e) {
        return [
            'status' => 'erro',
            'php' => PHP_VERSION,
            'database' => 'sem conexao',
            'detalhe' => $e->getMessage(),
        ];
    }
}

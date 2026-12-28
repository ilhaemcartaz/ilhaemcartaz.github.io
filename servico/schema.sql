CREATE TABLE IF NOT EXISTS tentativas (ip TEXT PRIMARY KEY, erros INTEGER NOT NULL, desde INTEGER NOT NULL);
-- acesso: resumo (SHA-256) da chave derivada do código. nome_id: nome sem acento e em minúsculas.
CREATE TABLE IF NOT EXISTS perfis (id TEXT PRIMARY KEY, nome TEXT NOT NULL, nome_id TEXT NOT NULL UNIQUE, acesso TEXT NOT NULL UNIQUE, dono INTEGER NOT NULL DEFAULT 0, meta TEXT, criado TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS marcas_perfil (perfil TEXT NOT NULL, id TEXT NOT NULL, dados TEXT NOT NULL, em TEXT NOT NULL, PRIMARY KEY (perfil, id));
-- perfis criados nas últimas 24 horas, para o limite por dia; ip é um resumo, não o endereço (as tabelas antigas "convites" e "convites_links" não são mais usadas)
CREATE TABLE IF NOT EXISTS cadastros (ip TEXT NOT NULL, em INTEGER NOT NULL);
-- chave reserva: uma por perfil, vale uma vez, sem prazo; o banco guarda só o resumo dela
CREATE TABLE IF NOT EXISTS reservas (perfil TEXT PRIMARY KEY, resumo TEXT NOT NULL, criado TEXT NOT NULL);
-- quantas vezes cada evento foi aberto (abriu) e quantas levaram à fonte (fonte), por dia. Sem perfil, aparelho nem endereço de internet
CREATE TABLE IF NOT EXISTS cliques (dia TEXT NOT NULL, evento TEXT NOT NULL, acao TEXT NOT NULL, total INTEGER NOT NULL, PRIMARY KEY (dia, evento, acao));

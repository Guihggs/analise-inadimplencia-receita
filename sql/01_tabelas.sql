-- Recorte do modelo do sistema de gestão original, adaptado para DuckDB.
-- Ficaram só as tabelas e colunas que a análise usa, sem usuários, auditoria e RLS.

create or replace table parametros (data_ref date);  -- substitui current_date, para o resultado não mudar a cada dia

create or replace table clientes (
  id bigint primary key, nome text not null, telefone text, interno boolean not null default false
);
create or replace table tratores (id bigint primary key, nome text not null);
create or replace table operadores (id bigint primary key, nome text not null);
create or replace table tipos_servico (id bigint primary key, nome text not null unique);

create or replace table servicos (
  id bigint primary key,
  codigo text,
  data date,
  trator_id bigint,
  operador_id bigint,
  cliente_id bigint not null,
  tipo_servico_id bigint,
  status text not null default 'realizado' check (status in ('agendado','realizado','cancelado')),
  horimetro_inicial numeric(10,2),
  horimetro_final numeric(10,2),
  horas numeric(10,2),
  valor_unitario numeric(10,2),
  valor_total numeric(12,2) not null default 0,
  desconto numeric(12,2) not null default 0,
  interno boolean not null default false,
  observacoes text,
  revisar boolean not null default false,
  motivo_revisao text,
  excluido_em timestamp
);

create or replace table pagamentos (
  id bigint primary key,
  cliente_id bigint not null,
  servico_id bigint,
  data date not null,
  data_estimada boolean not null default false,
  valor numeric(12,2) not null,
  forma text check (forma in ('pix','dinheiro','transferencia','outro')),
  excluido_em timestamp
);

create or replace table despesas (
  id bigint primary key,
  data date not null,
  categoria text not null,
  valor numeric(12,2) not null check (valor >= 0),
  trator_id bigint,
  excluido_em timestamp
);

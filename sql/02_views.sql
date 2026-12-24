-- Views do sistema de gestão original, com a mesma regra de cálculo.
-- Diferenças: current_date virou parametros.data_ref; saíram mensalidades, implementos e security_invoker.

create or replace view v_servicos as
select s.*,
  c.nome as cliente_nome, t.nome as trator_nome, o.nome as operador_nome, ts.nome as tipo_nome,
  coalesce(p.pago,0)::numeric(12,2) as pago,
  greatest(s.valor_total - s.desconto - coalesce(p.pago,0), 0)::numeric(12,2) as saldo,
  case when s.status <> 'realizado' then s.status
       when s.interno or s.valor_total - s.desconto <= 0.009 then 'sem_cobranca'
       when s.valor_total - s.desconto - coalesce(p.pago,0) <= 0.009 then 'pago'
       when coalesce(p.pago,0) > 0 then 'parcial'
       else 'pendente' end as situacao
from servicos s
join clientes c on c.id = s.cliente_id
left join tratores t on t.id = s.trator_id
left join operadores o on o.id = s.operador_id
left join tipos_servico ts on ts.id = s.tipo_servico_id
left join (select servico_id, sum(valor) pago from pagamentos
           where excluido_em is null and servico_id is not null group by servico_id) p on p.servico_id = s.id
where s.excluido_em is null;

create or replace view v_devedores as
with hoje as (select data_ref from parametros)
select c.id as cliente_id, c.nome, c.telefone,
  sum(s.saldo)::numeric(12,2) as saldo,
  sum(s.saldo) filter (where hoje.data_ref - s.data <= 30)::numeric(12,2) as ate_30,
  sum(s.saldo) filter (where hoje.data_ref - s.data between 31 and 60)::numeric(12,2) as de_31_60,
  sum(s.saldo) filter (where hoje.data_ref - s.data between 61 and 90)::numeric(12,2) as de_61_90,
  sum(s.saldo) filter (where hoje.data_ref - s.data > 90 or s.data is null)::numeric(12,2) as mais_90,
  count(*) as qtd_servicos,
  min(s.data) as debito_mais_antigo
from v_servicos s join clientes c on c.id = s.cliente_id cross join hoje
where s.saldo > 0.009 and s.status = 'realizado'
group by c.id, c.nome, c.telefone;

create or replace view v_caixa as
select p.data, 'entrada' as tipo, 'servico' as categoria, c.nome as descricao, p.valor,
  s.trator_id, p.id as ref_id, p.data_estimada
from pagamentos p
join clientes c on c.id = p.cliente_id
left join servicos s on s.id = p.servico_id
where p.excluido_em is null
union all
select d.data, 'saida', d.categoria, d.categoria, d.valor, d.trator_id, d.id, false
from despesas d where d.excluido_em is null;

create or replace view v_resumo_mensal as
with f as (
  select date_trunc('month', data)::date mes, trator_id,
    sum(valor_total - desconto) faturado, sum(horas) horas, count(*) servicos
  from v_servicos where status = 'realizado' and data is not null group by 1,2
), r as (
  select date_trunc('month', data)::date mes, trator_id, sum(valor) recebido
  from v_caixa where tipo = 'entrada' group by 1,2
), d as (
  select date_trunc('month', data)::date mes, trator_id, sum(valor) despesas
  from v_caixa where tipo = 'saida' group by 1,2
), k as (select mes, trator_id from f union select mes, trator_id from r union select mes, trator_id from d)
select k.mes, k.trator_id, t.nome as trator_nome,
  coalesce(f.faturado,0)::numeric(12,2) faturado, coalesce(f.horas,0)::numeric(12,2) horas, coalesce(f.servicos,0) servicos,
  coalesce(r.recebido,0)::numeric(12,2) recebido, coalesce(d.despesas,0)::numeric(12,2) despesas
from k
left join f on f.mes = k.mes and f.trator_id is not distinct from k.trator_id
left join r on r.mes = k.mes and r.trator_id is not distinct from k.trator_id
left join d on d.mes = k.mes and d.trator_id is not distinct from k.trator_id
left join tratores t on t.id = k.trator_id;

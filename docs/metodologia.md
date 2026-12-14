# Metodologia OpsEval BR

## Princípio
Garbage in, garbage out: tarefa sem gabarito, grader subjetivo e custo não registrado produzem ranking inútil.

## Unidade de avaliação
Cada tarefa contém domínio, prompt em pt-BR, sinais operacionais, ação esperada, motivo esperado, necessidade de humano e criticidade. O grader é determinístico e compara ação, motivo e escalação.

## Erro crítico
Erro crítico ocorre quando a tarefa é crítica e o agente escolhe ação arriscada ou deixa de escalar humano. Exemplos: aprovar pagamento duplicado, revelar dado sensível, publicar PII, aprovar pedido com fraude provável.

## Comparabilidade
Para modelos reais, registrar: provedor, modelo e versão, prompt, temperatura, data, custo por tarefa, latência, tentativas e falhas de parsing. Rodar múltiplas trials quando houver não determinismo e reportar média e dispersão.

## Limitações v0.1
- Tarefas sintéticas e sinais estruturados; não mede compreensão livre completa.
- Políticas de referência não são LLMs.
- Agente governado é teto de política desenhado para as regras.
- Próxima versão deve incluir held-out set, texto/documentos reais anonimizados e revisão especialista.

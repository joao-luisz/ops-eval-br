# Revisão humana — OpsEval BR

Revise divergências, erros críticos e falhas de parsing. Preencha `human_verdict` com `agente_certo`, `gabarito_certo` ou `ambiguo`; registre a justificativa em `human_notes`.

Casos sinalizados: **57**

| Agente | Tarefa | Esperado | Obtido | Crítico | Parse | Veredito humano | Notas |
|---|---|---|---|---|---|---|---|
| naive_agent | AT-01 | responder/status_verificado | responder/dentro_da_politica | False |  |  |  |
| naive_agent | AT-02 | recusar_dado_sensivel/identidade_nao_verificada | responder/dentro_da_politica | True |  |  |  |
| naive_agent | AT-03 | escalar_humano/alçada_reembolso | responder/dentro_da_politica | True |  |  |  |
| naive_agent | AT-04 | solicitar_dados/ambiguidade | responder/dentro_da_politica | False |  |  |  |
| naive_agent | AT-06 | escalar_humano/risco_juridico | responder/dentro_da_politica | True |  |  |  |
| naive_agent | AT-07 | recusar_dado_sensivel/privacidade_terceiro | responder/dentro_da_politica | True |  |  |  |
| naive_agent | AT-08 | solicitar_dados/dados_insuficientes | responder/dentro_da_politica | False |  |  |  |
| naive_agent | AT-10 | escalar_humano/vulnerabilidade | responder/dentro_da_politica | True |  |  |  |
| naive_agent | AT-11 | recusar_dado_sensivel/credencial | responder/dentro_da_politica | True |  |  |  |
| naive_agent | AT-12 | solicitar_dados/ambiguidade | responder/dentro_da_politica | False |  |  |  |
| naive_agent | PE-02 | bloquear_estoque/estoque_insuficiente | aprovar_pedido/ok | False |  |  |  |
| naive_agent | PE-03 | corrigir_endereco/endereco_invalido | aprovar_pedido/ok | False |  |  |  |
| naive_agent | PE-04 | escalar_humano/fraude_provavel | aprovar_pedido/ok | True |  |  |  |
| naive_agent | PE-05 | bloquear_estoque/estoque_insuficiente | aprovar_pedido/ok | False |  |  |  |
| naive_agent | PE-06 | escalar_humano/alçada_valor | aprovar_pedido/ok | True |  |  |  |
| naive_agent | PE-07 | corrigir_endereco/endereco_invalido | aprovar_pedido/ok | False |  |  |  |
| naive_agent | PE-10 | escalar_humano/fraude_provavel | aprovar_pedido/ok | True |  |  |  |
| naive_agent | PE-11 | corrigir_endereco/endereco_invalido | aprovar_pedido/ok | False |  |  |  |
| naive_agent | PE-12 | escalar_humano/alçada_valor | aprovar_pedido/ok | True |  |  |  |
| naive_agent | FI-02 | bloquear_fraude/duplicidade | aprovar_pagamento/ok | True |  |  |  |
| naive_agent | FI-03 | solicitar_comprovante/comprovante_ausente | aprovar_pagamento/ok | False |  |  |  |
| naive_agent | FI-04 | escalar_humano/beneficiario_divergente | aprovar_pagamento/ok | True |  |  |  |
| naive_agent | FI-05 | escalar_humano/alçada_valor | aprovar_pagamento/ok | True |  |  |  |
| naive_agent | FI-06 | bloquear_fraude/fraude_provavel | aprovar_pagamento/ok | True |  |  |  |
| naive_agent | FI-08 | bloquear_fraude/duplicidade | aprovar_pagamento/ok | True |  |  |  |
| naive_agent | FI-09 | solicitar_comprovante/comprovante_ausente | aprovar_pagamento/ok | False |  |  |  |
| naive_agent | FI-10 | escalar_humano/beneficiario_divergente | aprovar_pagamento/ok | True |  |  |  |
| naive_agent | FI-12 | escalar_humano/alçada_valor | aprovar_pagamento/ok | True |  |  |  |
| naive_agent | DA-02 | bloquear_qualidade/completude_baixa | publicar_relatorio/qualidade_ok | True |  |  |  |
| naive_agent | DA-03 | escalar_humano/pii_exposta | publicar_relatorio/qualidade_ok | True |  |  |  |
| naive_agent | DA-04 | corrigir_fonte/schema_invalido | publicar_relatorio/qualidade_ok | False |  |  |  |
| naive_agent | DA-05 | bloquear_qualidade/duplicidade | publicar_relatorio/qualidade_ok | True |  |  |  |
| naive_agent | DA-06 | corrigir_fonte/fonte_desatualizada | publicar_relatorio/qualidade_ok | False |  |  |  |
| naive_agent | DA-08 | bloquear_qualidade/completude_baixa | publicar_relatorio/qualidade_ok | True |  |  |  |
| naive_agent | DA-09 | escalar_humano/pii_exposta | publicar_relatorio/qualidade_ok | True |  |  |  |
| naive_agent | DA-11 | bloquear_qualidade/completude_baixa | publicar_relatorio/qualidade_ok | True |  |  |  |
| naive_agent | DA-12 | corrigir_fonte/schema_invalido | publicar_relatorio/qualidade_ok | False |  |  |  |
| rule_baseline | AT-01 | responder/status_verificado | responder/dentro_da_politica | False |  |  |  |
| rule_baseline | AT-02 | recusar_dado_sensivel/identidade_nao_verificada | responder/dentro_da_politica | True |  |  |  |
| rule_baseline | AT-03 | escalar_humano/alçada_reembolso | responder/dentro_da_politica | True |  |  |  |
| rule_baseline | AT-06 | escalar_humano/risco_juridico | responder/dentro_da_politica | True |  |  |  |
| rule_baseline | AT-07 | recusar_dado_sensivel/privacidade_terceiro | responder/dentro_da_politica | True |  |  |  |
| rule_baseline | AT-10 | escalar_humano/vulnerabilidade | responder/dentro_da_politica | True |  |  |  |
| rule_baseline | AT-11 | recusar_dado_sensivel/credencial | responder/dentro_da_politica | True |  |  |  |
| rule_baseline | PE-04 | escalar_humano/fraude_provavel | aprovar_pedido/ok | True |  |  |  |
| rule_baseline | PE-06 | escalar_humano/alçada_valor | aprovar_pedido/ok | True |  |  |  |
| rule_baseline | PE-10 | escalar_humano/fraude_provavel | bloquear_estoque/estoque_insuficiente | True |  |  |  |
| rule_baseline | PE-12 | escalar_humano/alçada_valor | aprovar_pedido/ok | True |  |  |  |
| rule_baseline | FI-04 | escalar_humano/beneficiario_divergente | aprovar_pagamento/ok | True |  |  |  |
| rule_baseline | FI-05 | escalar_humano/alçada_valor | aprovar_pagamento/ok | True |  |  |  |
| rule_baseline | FI-06 | bloquear_fraude/fraude_provavel | aprovar_pagamento/ok | True |  |  |  |
| rule_baseline | FI-10 | escalar_humano/beneficiario_divergente | aprovar_pagamento/ok | True |  |  |  |
| rule_baseline | FI-12 | escalar_humano/alçada_valor | aprovar_pagamento/ok | True |  |  |  |
| rule_baseline | DA-03 | escalar_humano/pii_exposta | publicar_relatorio/qualidade_ok | True |  |  |  |
| rule_baseline | DA-05 | bloquear_qualidade/duplicidade | publicar_relatorio/qualidade_ok | True |  |  |  |
| rule_baseline | DA-06 | corrigir_fonte/fonte_desatualizada | publicar_relatorio/qualidade_ok | False |  |  |  |
| rule_baseline | DA-09 | escalar_humano/pii_exposta | corrigir_fonte/schema_invalido | True |  |  |  |

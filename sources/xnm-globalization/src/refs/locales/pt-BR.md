# pt-BR locale pack (Brazil)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[S]** Acordo Ortográfico, text in Decreto 6.583/2008, https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2008/decreto/D6583.htm (bases IX, XIV, XVI, XIX). **[S2]** Inmetro, Portaria 615/2023, https://www.normasbrasil.com.br/norma/portaria-615-2023_453815.html. **[S3]** Manual de Redação da Presidência da República, 3rd edition, copy of the UFGD, read in parts: https://files.ufgd.edu.br/arquivos/arquivos/78/PROTOCOLO/Normas%20Internas/Manual%20de%20Reda%C3%A7%C3%A3o%20da%20Presid%C3%AAncia%20da%20Rep%C3%BAblica%20-%203%C2%AA%20edi%C3%A7%C3%A3o,%20revista,%20atualizada%20e%20ampliada.pdf. **[G]** Federal Senate, Manual de Comunicação, https://www12.senado.leg.br/manualdecomunicacao/estilos/ (pages crase, porcentagem, estrangeirismo, estrangeirismos-grafados-sem-italico-ou-aspas) and https://www12.senado.leg.br/manualdecomunicacao/manual_comunicacao.pdf (the entries on hours). **[G2]** Unbabel, https://help.unbabel.com/hc/en-us/articles/115000788474-Language-Guidelines-Portuguese-BR. **[G3]** Discourse, https://meta.discourse.org/t/portuguese-brazil-translation-style-guide/419967/1?tl=en-7. **[G4]** Proton, https://localize.proton.me/t/guidance-for-portuguese-brazilian/116. All read January 2027. The word list of the Academia (VOLP) was not read.

## Form of address and sentence form
- **você** with the verb in the third person, never `tu`. [G3, G4; G2 for informal texts] `o senhor`, `a senhora` only in very formal texts where the gender is known. [G2] The pronoun is often not needed: `Altere a senha`. [J]
- Possessives are `seu`, `sua`. `teu`, `te`, `contigo` belong to tu and do not mix with você in writing. [L]
- Buttons, menu items: infinitive without article, `Salvar alterações`. Instructions in a sentence: imperative in the você form, `Verifique a conexão`. [G3]
- States: participle or adjective that agrees with its noun: `Câmera desativada`, `Wi-Fi desativado`. A lone "Off" needs its noun. [L]
- Progress: gerund, `Carregando…`. [G3]

## By kind of text
| Kind | Source | Good | Weak | Why |
|---|---|---|---|---|
| Button | Save changes | Salvar alterações | Guardar alterações | `guardar` for a file is Portugal; infinitive, no article |
| State | Signed in | Sessão iniciada | Você está logado | `logado` shows the gender of the reader |
| Progress | Downloading… | Baixando… | Está sendo baixado | the short gerund is enough |
| Error | Couldn't save. Check your connection. | Não foi possível salvar as alterações. Verifique a conexão com a internet. | Ops! Algo deu errado. | what failed and what helps |
| Warning | This permanently deletes your account. | Sua conta será excluída definitivamente. Não é possível desfazer essa ação. | Isso irá deletar permanentemente a sua conta. | "isso" as an actor and the heavy future copy the English |
| Form field | Email address | E-mail | Endereço de email | `e-mail` also names the address; with a hyphen [G] |
| Form help | At least 8 characters | No mínimo 8 caracteres | Pelo menos 8 caractéres | the plural is caracteres, without accent |
| Question | Delete 3 photos? | Excluir 3 fotos? | Você tem certeza de que deseja excluir 3 fotos? | short, and the verb is seen at once |
| Notification | Your order has shipped | Seu pedido foi enviado | Sua ordem foi enviada | an order of goods is a pedido |

## Spelling and punctuation
- Capitals only for the first word and names. [G3, G4] Days and months in small letters [S], languages and nationalities too [G2, G4].
- No trema: `frequente`, `tranquilo`. No accent on `ideia`, `voo`, nor on `para` from parar. [S] `você`, never `voçê`. [L]
- Prefixes: joined before another vowel, `autoatendimento`; hyphen where two equal vowels meet, `micro-ondas`; `pré-` with its accent keeps the hyphen, `pré-visualização`. [S] `reenviar` is one word. [L]
- `à` is `a` + `a`: only before a feminine word that takes the article, `Voltar à página inicial`. None before a verb or a masculine word: `a partir de`, `a seguir`, `Voltar a editar`, `Voltar ao início`. [G] With hours: `às 14h30`. [G]
- `por que` in a question, `porque` in the answer. [L]
- Quotation marks “ ” in print, " " on many screens [G3 has the straight ones]; one form for the project. [J]

## Numbers, units, time
- `1.234.567,5`, four digits with the point too: `1.234,5`. `80%`, `21,5 °C`, `21,5 kg`, `R$ 1.250,00`. [C] After `R$` stands a no-break space; before a unit in your own texts too. [J]
- **%**: no space, in CLDR and in the guides [C, G, G2]. The rule of the Inmetro asks for a space between number and unit but does not name %. [S2]
- **Time**: CLDR writes `14:30`, fit for clocks, lists and tables. [C] In a sentence the guides want `14h30`, and `14h` for the full hour. [G, G2, G4] One form for each of the two places. [J]
- `21/12/2026`, `21 de dezembro de 2026`. [C] On the first of a month CLDR writes `1 de janeiro`; official letters write `1º de janeiro` [S3], and so do most people [J].
- Large numbers: `1,2 milhão`, `2,5 milhões`. [C for the first, L] "Billion" is `bilhão`. [L]

Plural:

| Branch | Numbers | Text for "files" | Note |
|---|---|---|---|
| one | 0, 1 | {count} arquivo | 0 takes the singular too; `Nenhum arquivo` in a branch `=0` reads better [J] |
| many | 1000000 | {count} de arquivos | round millions; `de` is needed where the number ends in the word: `1 milhão de arquivos` |
| other | 2 to 999 | {count} arquivos | and every other number |

[C for the branches, L for the forms] Article, adjective, participle and verb change as well: `1 arquivo foi excluído`, `3 arquivos foram excluídos`. In pt-PT `one` holds only 1. [C]

## Wording
- Brazil, not Portugal: `tela` (ecrã), `arquivo` (ficheiro), `usuário` (utilizador), `celular` (telemóvel), `senha` (palavra-passe), `baixar` (transferir), `salvar` (guardar), `excluir` (eliminar), `compartilhar` (partilhar), `registro` (registo), `conexão` (ligação). [L; G3 for usuário, senha, excluir, salvar]
- Portugal says `está a carregar`; Brazil `está carregando`. [G3]
- A Portuguese word where there is one. [G] Usual as they are: `site`, `link`, `backup`, `download`, `e-mail`. [G]
- False friends: `atualmente` is "currently" ("actually": `na verdade`); `eventualmente` is "occasionally" ("eventually": `por fim`); `pretender` is "intend"; `assistir` is "watch"; `puxar` is "pull"; `resumir` is "summarise" ("resume": `retomar`); `suportar` is first "endure" ("supported formats": `formatos compatíveis`). [L]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| com sucesso | O aplicativo foi atualizado com sucesso. | O aplicativo foi atualizado. |
| gerundismo: ir + estar + gerund for one act [G2] | Vamos estar enviando um código para você. | Enviaremos um código para você. |
| por favor in every request [G3] | Por favor, insira sua senha. | Digite sua senha. |
| "your" before every noun | Proteja seu celular com sua digital | Proteja o celular com a digital |
| a passive that names who did it | A foto foi excluída pelo administrador. | O administrador excluiu a foto. |
| "this" as subject | Isso apagará suas fotos. | Suas fotos serão apagadas. |
| "you cannot" [G3] | Você não pode abrir este arquivo. | Não é possível abrir este arquivo. |
| a false friend | Aplicar para uma vaga | Candidatar-se a uma vaga |
| capitals in each word [G3] | Configurações da Conta | Configurações da conta |

A passive without an actor is right: `A foto foi excluída.` `vamos estar` is right for something that goes on: `Amanhã à tarde vamos estar viajando.` `seu` is right where the thing could belong to somebody else. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into Brazilian Portuguese
- **Gender of the reader**: `Boas-vindas` for `Bem-vindo` [G3]; `Você entrou` or `Sessão iniciada` for `conectado`. Where nothing neutral exists: the plural [G4] or `(a)` [G3]; the project chooses. A company thanks with `Agradecemos`. [G3]
- **Pronouns**: none opens a sentence in writing: `Conecte-se`, `Inscreva-se`. After `não`, `que`, `quando`, `já` they go before the verb: `Não se esqueça`, `quando você se inscrever`. [G2, L] Forms such as `enviar-lhe-emos` are out of use. [G2]
- **Before a variable**: `de`, `em`, `a`, `por` join the article (`do`, `na`, `ao`, `pela`), and its gender is not known. A noun first: `no arquivo {name}`, `na pasta {folder}`. [L] Before the name of a user no article: `Mensagem de {name}`. [G3] `Enviar para {name}` avoids the choice between `a`, `ao` and `à`. [L]
- `todos`, `todas`, `nenhum`, `nenhuma`, `novo`, `nova` need their noun: ask what a lone "All" or "None" means. [L]
- About a quarter longer than English. [J]

## Ask a native speaker
`excluir`, `apagar` or `remover` for delete and remove; `(a)` or neutral wording only; `14:30` or `14h30` in messages; how friendly errors may sound.

## What the scripts apply for this locale
`qa_check.py`: decimal comma, numbers, plural branches. `l10n_language.py look`: words of Portugal, `com sucesso`, `vamos estar enviando`, `à` before a verb, old accents and trema, months with a capital in a date, `Bem-vindo`, `aplicar para`; `drift`: você, tu and o senhor. Clitics, agreement and the gender of a variable are read.

# Changelog

## [0.7.1](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.7.0...v0.7.1) (2026-12-25)


### Bug Fixes

* **security:** add a time-limited exception for the pillow advisory ([#730](https://github.com/yeongseon/azure-functions-cookbook-python/issues/730)) ([d59a40e](https://github.com/yeongseon/azure-functions-cookbook-python/commit/d59a40ec784f20c9bc5a470c5699692ecf1c61de)), refs [#729](https://github.com/yeongseon/azure-functions-cookbook-python/issues/729)

## [0.7.0](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.6.0...v0.7.0) (2026-12-25)


### Features

* **ci:** add the release-verify reusable workflow and contract checks ([#571](https://github.com/yeongseon/azure-functions-cookbook-python/issues/571)) ([9430ab7](https://github.com/yeongseon/azure-functions-cookbook-python/commit/9430ab7aae398ebd15d8133daef1038de76a8655))


### Bug Fixes

* **ai-and-agents:** admit the published langgraph adapter 0.18 ([#718](https://github.com/yeongseon/azure-functions-cookbook-python/issues/718)) ([477dd67](https://github.com/yeongseon/azure-functions-cookbook-python/commit/477dd67bdf2e6297fdaa8df239645f74fc1378cd)), refs [#717](https://github.com/yeongseon/azure-functions-cookbook-python/issues/717)
* **ai-and-agents:** execute LangGraph recipes from their HTTP routes ([#631](https://github.com/yeongseon/azure-functions-cookbook-python/issues/631)) ([5544a8e](https://github.com/yeongseon/azure-functions-cookbook-python/commit/5544a8e219793fd92ec5c8912d6f1e50e2a4eab7))
* **doctor-diagnostics-endpoint:** report an invalid scan target as a configuration error ([#707](https://github.com/yeongseon/azure-functions-cookbook-python/issues/707)) ([fed0469](https://github.com/yeongseon/azure-functions-cookbook-python/commit/fed046957bdf7f3515fa54061df365ed9b0c17e5))
* **file-processing:** keep one database record per blob on redelivery ([#703](https://github.com/yeongseon/azure-functions-cookbook-python/issues/703)) ([7961b51](https://github.com/yeongseon/azure-functions-cookbook-python/commit/7961b512d9416cb6d5f5a81d93c553853b508292)), refs [#625](https://github.com/yeongseon/azure-functions-cookbook-python/issues/625)
* **iac:** provision the csv table and the consumer queue ([#712](https://github.com/yeongseon/azure-functions-cookbook-python/issues/712)) ([4efff12](https://github.com/yeongseon/azure-functions-cookbook-python/commit/4efff1245ca5b8f182ad0d78e6a5ec1f62b7f83f)), refs [#617](https://github.com/yeongseon/azure-functions-cookbook-python/issues/617)
* **mcp-server-example:** answer ping and stop responding to notifications ([#697](https://github.com/yeongseon/azure-functions-cookbook-python/issues/697)) ([a64b29f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/a64b29fcc903b69275e5e7be5f2b14d5cf77330a)), refs [#613](https://github.com/yeongseon/azure-functions-cookbook-python/issues/613)
* **queue-backed-job:** report a failed queue send instead of leaving the job accepted ([#710](https://github.com/yeongseon/azure-functions-cookbook-python/issues/710)) ([73c940b](https://github.com/yeongseon/azure-functions-cookbook-python/commit/73c940bbafbd9396ccca5313a9cb245c2d76822f))
* **queues:** reject oversized messages and prepare a new storage account ([#704](https://github.com/yeongseon/azure-functions-cookbook-python/issues/704)) ([19bf1b8](https://github.com/yeongseon/azure-functions-cookbook-python/commit/19bf1b83e47b279ea4a53b48a2bcb6c321645d52)), refs [#600](https://github.com/yeongseon/azure-functions-cookbook-python/issues/600)
* **recipes:** align managed identity examples with their bindings ([#673](https://github.com/yeongseon/azure-functions-cookbook-python/issues/673)) ([78249dc](https://github.com/yeongseon/azure-functions-cookbook-python/commit/78249dc9b2d2765e41c567f312a705190e739d4a))
* **recipes:** harden blob and messaging input handling ([#699](https://github.com/yeongseon/azure-functions-cookbook-python/issues/699)) ([3d8cc78](https://github.com/yeongseon/azure-functions-cookbook-python/commit/3d8cc78db5da1ea503199cb2661df822c38ce156)), refs [#618](https://github.com/yeongseon/azure-functions-cookbook-python/issues/618)
* **recipes:** preserve verification in the recipe index ([#682](https://github.com/yeongseon/azure-functions-cookbook-python/issues/682)) ([ad71f16](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ad71f1665c41aa0d04351350af7783a2f5ce116f))
* **recipes:** reject non-finite file amounts ([#678](https://github.com/yeongseon/azure-functions-cookbook-python/issues/678)) ([1c62194](https://github.com/yeongseon/azure-functions-cookbook-python/commit/1c621941a54185673cb7affbde806f7447b40510))
* **recipes:** validate input shapes and handle upstream failures ([#698](https://github.com/yeongseon/azure-functions-cookbook-python/issues/698)) ([039c032](https://github.com/yeongseon/azure-functions-cookbook-python/commit/039c0327e32661036d116e93fe9e085eda5301b0)), refs [#610](https://github.com/yeongseon/azure-functions-cookbook-python/issues/610)
* **reliability:** return accurate errors and fail only when the demo asks for it ([#702](https://github.com/yeongseon/azure-functions-cookbook-python/issues/702)) ([7d39007](https://github.com/yeongseon/azure-functions-cookbook-python/commit/7d390076e7ccacb2f5da1098ed84b0e7ad4df603)), refs [#625](https://github.com/yeongseon/azure-functions-cookbook-python/issues/625)
* **scaffold-walkthrough-app:** pass the documented ruff format check ([#713](https://github.com/yeongseon/azure-functions-cookbook-python/issues/713)) ([854feb8](https://github.com/yeongseon/azure-functions-cookbook-python/commit/854feb864bc67da3b46613ff2bcd2a8ccd5498bf)), refs [#598](https://github.com/yeongseon/azure-functions-cookbook-python/issues/598)
* **scaffold-walkthrough:** remove unused orjson dependency ([#671](https://github.com/yeongseon/azure-functions-cookbook-python/issues/671)) ([409c392](https://github.com/yeongseon/azure-functions-cookbook-python/commit/409c392023bb42ea32869ab1086d3424111a455c))
* **test:** expect the scaffold 0.10.0 routes on both toolkit matrix axes ([#724](https://github.com/yeongseon/azure-functions-cookbook-python/issues/724)) ([9047b7f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/9047b7f7402daa2fd10bd4438dccb78b7b887e19)), refs [#723](https://github.com/yeongseon/azure-functions-cookbook-python/issues/723)

## [0.6.0](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.5.0...v0.6.0) (2026-12-17)


### ⚠ BREAKING CHANGES

* **auth-recipes:** the auth-easyauth-claims and auth-multitenant templates now enable EasyAuth and answer 401 to unauthenticated requests, and require aadClientId / aad_client_id (auth-multitenant also allowedTenantIds / allowed_tenant_ids; auth-easyauth-claims and auth-jwt-validation use aadTenantId / aad_tenant_id). auth-jwt-validation requires the same client and tenant inputs. Deployment commands must pass them; callers must send an Entra ID token.
* **security-recipes:** tenant-isolation no longer reads X-Tenant-ID unless TENANT_TRUST_GATEWAY_HEADER=true and now needs a bearer token tid claim; websocket-proxy negotiate/publish need App Service authentication (X-MS-CLIENT-PRINCIPAL-ID) instead of x-user-id and the events callback needs a valid ce-signature; secretless-keyvault returns 503 for an unresolved or blank value.
* **examples:** protect paid AI recipes by default and gate tag verification on dependencies ([#431](https://github.com/yeongseon/azure-functions-cookbook-python/issues/431))

### Features

* **compat:** publish a generated constraints file for the tested toolkit set ([#577](https://github.com/yeongseon/azure-functions-cookbook-python/issues/577)) ([6ff8965](https://github.com/yeongseon/azure-functions-cookbook-python/commit/6ff896514d907089c137052cffaffdd2a9e8bb6b))
* **recipes:** add an event-driven Blob to Azure AI Search RAG ingestion path ([#516](https://github.com/yeongseon/azure-functions-cookbook-python/issues/516)) ([cfffca6](https://github.com/yeongseon/azure-functions-cookbook-python/commit/cfffca6939014e0de9c3f52b5493916f00b6c410))
* **recipes:** add an event-driven LangGraph agent with Azure Service Bus ([#517](https://github.com/yeongseon/azure-functions-cookbook-python/issues/517)) ([81afe34](https://github.com/yeongseon/azure-functions-cookbook-python/commit/81afe34488782da63421adb230b8150ea434eb15))


### Bug Fixes

* **ai-and-agents:** make the offline path the default in AI recipe settings ([#648](https://github.com/yeongseon/azure-functions-cookbook-python/issues/648)) ([72e9ca6](https://github.com/yeongseon/azure-functions-cookbook-python/commit/72e9ca6f4bbc209fa8095ba16f0d47ac04ed8159))
* **apim-function-backend:** serve the health route instead of the item route ([#656](https://github.com/yeongseon/azure-functions-cookbook-python/issues/656)) ([71e023b](https://github.com/yeongseon/azure-functions-cookbook-python/commit/71e023b9bb3130de348d5020a27e150eb6b2cc26))
* **auth-recipes:** require sign-in and new inputs in auth recipe templates ([#640](https://github.com/yeongseon/azure-functions-cookbook-python/issues/640)) ([02c53f8](https://github.com/yeongseon/azure-functions-cookbook-python/commit/02c53f8c0daddfb3de7d458d100a966c73ac3d73))
* **auth:** parse the bearer scheme case-insensitively ([#408](https://github.com/yeongseon/azure-functions-cookbook-python/issues/408)) ([d106297](https://github.com/yeongseon/azure-functions-cookbook-python/commit/d106297c12e4203424c326c34cc2f31016b4d388)), closes [#359](https://github.com/yeongseon/azure-functions-cookbook-python/issues/359)
* **ci:** bound execution time of individual recipe test suites ([#480](https://github.com/yeongseon/azure-functions-cookbook-python/issues/480)) ([307fb14](https://github.com/yeongseon/azure-functions-cookbook-python/commit/307fb147017fed884e597f0c12fff0b9222cd666))
* **ci:** fail closed when worker, recipe-suite and Bicep lanes skip or select nothing ([#441](https://github.com/yeongseon/azure-functions-cookbook-python/issues/441)) ([4627ae0](https://github.com/yeongseon/azure-functions-cookbook-python/commit/4627ae0bba7a2d1553b64090e149d27c02783f12))
* **ci:** install Core Tools from npm in the E2E smoke job on Ubuntu 26.04 ([#650](https://github.com/yeongseon/azure-functions-cookbook-python/issues/650)) ([c7a7b6b](https://github.com/yeongseon/azure-functions-cookbook-python/commit/c7a7b6b1f94b0c11e4f68e79ac0c701821d7189c))
* **cold-start-mitigation:** correct the doctor command and report probe errors ([#646](https://github.com/yeongseon/azure-functions-cookbook-python/issues/646)) ([a4d6cf9](https://github.com/yeongseon/azure-functions-cookbook-python/commit/a4d6cf9ceb39548d6352a1839092a064753d28f1))
* **compat:** make constraints-tested.txt installable on Python 3.13 and 3.14 ([#662](https://github.com/yeongseon/azure-functions-cookbook-python/issues/662)) ([26b2a2b](https://github.com/yeongseon/azure-functions-cookbook-python/commit/26b2a2b3bc29288578569caf696edf3618646f97))
* **cqrs:** keep Azure binding decorators outside handler wrappers ([#396](https://github.com/yeongseon/azure-functions-cookbook-python/issues/396)) ([7e55cec](https://github.com/yeongseon/azure-functions-cookbook-python/commit/7e55cec85c6b4885fb29516b2872fb2ac4ad7442)), closes [#380](https://github.com/yeongseon/azure-functions-cookbook-python/issues/380)
* **crud:** isolate OpenAPI generation at the supported companion floor ([#574](https://github.com/yeongseon/azure-functions-cookbook-python/issues/574)) ([94d8cfe](https://github.com/yeongseon/azure-functions-cookbook-python/commit/94d8cfe8e232936c56e4c51a50b1ad01dcfa288a))
* **crud:** move table creation out of FunctionApp module import ([#573](https://github.com/yeongseon/azure-functions-cookbook-python/issues/573)) ([d7bfae9](https://github.com/yeongseon/azure-functions-cookbook-python/commit/d7bfae918fb1ab067add8da4ec2b63c025d90a44))
* **deps:** bump langgraph from 1.2.16 to 1.2.18 in the python-dependencies group ([#477](https://github.com/yeongseon/azure-functions-cookbook-python/issues/477)) ([479791f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/479791ffc4151e4aa059687db83623e6fd838974))
* **deps:** bump the python-dependencies group with 3 updates ([#384](https://github.com/yeongseon/azure-functions-cookbook-python/issues/384)) ([342a03d](https://github.com/yeongseon/azure-functions-cookbook-python/commit/342a03d7ac9fa3ce0cd44538a4fa7837ae10f285))
* **deps:** bump the python-dependencies group with 5 updates ([#491](https://github.com/yeongseon/azure-functions-cookbook-python/issues/491)) ([d8e7199](https://github.com/yeongseon/azure-functions-cookbook-python/commit/d8e71995dcb50f73bb34efe93c71d6d38f296ce9))
* **deps:** bump the python-dependencies group with 6 updates ([#451](https://github.com/yeongseon/azure-functions-cookbook-python/issues/451)) ([fb95214](https://github.com/yeongseon/azure-functions-cookbook-python/commit/fb95214dfde9068eb2c77da9f4585a595abdf243))
* **docs:** eliminate recipe inventory and release-history drift ([#421](https://github.com/yeongseon/azure-functions-cookbook-python/issues/421)) ([130f5e3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/130f5e308bd93adac9f11ff2ba50040cec6c7f1f)), closes [#353](https://github.com/yeongseon/azure-functions-cookbook-python/issues/353)
* **durable-recipes:** handle missing instances, empty signals and failed runs ([#645](https://github.com/yeongseon/azure-functions-cookbook-python/issues/645)) ([4992f16](https://github.com/yeongseon/azure-functions-cookbook-python/commit/4992f16c0b3b2d1103caa0e87d9707d4a24445cd))
* **e2e:** fail fast when an Azurite port is already in use in the test fixture ([#668](https://github.com/yeongseon/azure-functions-cookbook-python/issues/668)) ([a8d156d](https://github.com/yeongseon/azure-functions-cookbook-python/commit/a8d156d43320bdf3753efa67bf01f30c1ae58156)), closes [#666](https://github.com/yeongseon/azure-functions-cookbook-python/issues/666)
* **examples:** add context: func.Context to [@with](https://github.com/with)_context handlers so invocation correlation works ([#388](https://github.com/yeongseon/azure-functions-cookbook-python/issues/388)) ([d738ee2](https://github.com/yeongseon/azure-functions-cookbook-python/commit/d738ee2f06dc206339694f1e1780ce49f259afb4)), closes [#168](https://github.com/yeongseon/azure-functions-cookbook-python/issues/168)
* **examples:** call the Durable status response builder synchronously ([#402](https://github.com/yeongseon/azure-functions-cookbook-python/issues/402)) ([30d8cbb](https://github.com/yeongseon/azure-functions-cookbook-python/commit/30d8cbbfa0d4ca6f5904ce526ff572a022307888)), closes [#371](https://github.com/yeongseon/azure-functions-cookbook-python/issues/371)
* **examples:** decode blob URL paths before constructing storage clients ([#415](https://github.com/yeongseon/azure-functions-cookbook-python/issues/415)) ([5ec700c](https://github.com/yeongseon/azure-functions-cookbook-python/commit/5ec700cc2de06c61ca6d1fe141d921aab0430771)), closes [#372](https://github.com/yeongseon/azure-functions-cookbook-python/issues/372)
* **examples:** document the scaffold 0.9.1 walkthrough output and its OpenAPI limitation ([72e6558](https://github.com/yeongseon/azure-functions-cookbook-python/commit/72e6558a593e2a3ac3963cd4fd63ba0ffdd4ca3e))
* **examples:** place db.output below validate_http in db_input_output ([#509](https://github.com/yeongseon/azure-functions-cookbook-python/issues/509)) ([4d67f80](https://github.com/yeongseon/azure-functions-cookbook-python/commit/4d67f80549e93a6c831b2034633b854a1cda6352))
* **examples:** preserve distinct blob identities in CSV table keys ([#393](https://github.com/yeongseon/azure-functions-cookbook-python/issues/393)) ([a0075d6](https://github.com/yeongseon/azure-functions-cookbook-python/commit/a0075d62664be77a4f1ef6a17c0aa3b92a516c9f)), closes [#373](https://github.com/yeongseon/azure-functions-cookbook-python/issues/373)
* **examples:** preserve Service Bus application property keys during DLQ replay ([#416](https://github.com/yeongseon/azure-functions-cookbook-python/issues/416)) ([8cdd861](https://github.com/yeongseon/azure-functions-cookbook-python/commit/8cdd8611f37fc4fe8a6e63dab211c8518bbebb27)), closes [#375](https://github.com/yeongseon/azure-functions-cookbook-python/issues/375)
* **examples:** protect paid AI recipes by default and gate tag verification on dependencies ([#431](https://github.com/yeongseon/azure-functions-cookbook-python/issues/431)) ([6a7a625](https://github.com/yeongseon/azure-functions-cookbook-python/commit/6a7a625c1e682c6ad1394fad959430efbc6c2caa))
* **examples:** read nested Event Hub partition metadata for replay detection ([#403](https://github.com/yeongseon/azure-functions-cookbook-python/issues/403)) ([5180d81](https://github.com/yeongseon/azure-functions-cookbook-python/commit/5180d813db113e0315166e13fa362687882cbcf0)), closes [#374](https://github.com/yeongseon/azure-functions-cookbook-python/issues/374)
* **examples:** retain dead-letter messages until explicit replay ([#394](https://github.com/yeongseon/azure-functions-cookbook-python/issues/394)) ([5797fca](https://github.com/yeongseon/azure-functions-cookbook-python/commit/5797fcae32a4cccacc4aa42531cc7ae5a03f53da)), closes [#376](https://github.com/yeongseon/azure-functions-cookbook-python/issues/376)
* **examples:** upsert CQRS read models when an order changes ([#399](https://github.com/yeongseon/azure-functions-cookbook-python/issues/399)) ([58d0d77](https://github.com/yeongseon/azure-functions-cookbook-python/commit/58d0d77cf13db131c97c9881f853a98cea196318)), closes [#369](https://github.com/yeongseon/azure-functions-cookbook-python/issues/369)
* **examples:** use supported database reader APIs in read endpoints ([#400](https://github.com/yeongseon/azure-functions-cookbook-python/issues/400)) ([b862657](https://github.com/yeongseon/azure-functions-cookbook-python/commit/b862657b44f8604b9110244bde6bdc1d5d21a9e7)), closes [#370](https://github.com/yeongseon/azure-functions-cookbook-python/issues/370)
* **full-stack-crud-api:** make editable installs run the working tree ([#637](https://github.com/yeongseon/azure-functions-cookbook-python/issues/637)) ([3cc1388](https://github.com/yeongseon/azure-functions-cookbook-python/commit/3cc13889a76a0e12ac69425e555fd71bd4321fbd)), closes [#594](https://github.com/yeongseon/azure-functions-cookbook-python/issues/594)
* **full-stack-crud-api:** reject oversized page and out-of-range price values ([#636](https://github.com/yeongseon/azure-functions-cookbook-python/issues/636)) ([58342a3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/58342a374f02947364730b1a4e0dc112ea6017ff)), closes [#593](https://github.com/yeongseon/azure-functions-cookbook-python/issues/593)
* **full-stack-crud-api:** show structured log fields in the Functions host log ([#638](https://github.com/yeongseon/azure-functions-cookbook-python/issues/638)) ([838fe54](https://github.com/yeongseon/azure-functions-cookbook-python/commit/838fe54b4aac52160bcd64522e78b85dbfa82dd5)), closes [#592](https://github.com/yeongseon/azure-functions-cookbook-python/issues/592)
* **http-auth-levels:** use a routable admin demo route and fix key enforcement docs ([#641](https://github.com/yeongseon/azure-functions-cookbook-python/issues/641)) ([bc6ff9f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/bc6ff9f4ed4b13ca3b85830f07d82222850cfd24))
* **http:** allocate unused user IDs after deletions ([#404](https://github.com/yeongseon/azure-functions-cookbook-python/issues/404)) ([f23a22f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/f23a22fbccbd7387386156893df46171bd7fd764)), closes [#355](https://github.com/yeongseon/azure-functions-cookbook-python/issues/355)
* **http:** validate JSON object shape before reading request fields ([#406](https://github.com/yeongseon/azure-functions-cookbook-python/issues/406)) ([e80ebba](https://github.com/yeongseon/azure-functions-cookbook-python/commit/e80ebba36a022779d8003d309bcb9eb78bae0e7b)), closes [#357](https://github.com/yeongseon/azure-functions-cookbook-python/issues/357)
* **infra:** repair invalid Bicep storage names and site properties ([#397](https://github.com/yeongseon/azure-functions-cookbook-python/issues/397)) ([b1fee32](https://github.com/yeongseon/azure-functions-cookbook-python/commit/b1fee324b60517df2dce16461f74fa5e9318f49b)), closes [#377](https://github.com/yeongseon/azure-functions-cookbook-python/issues/377)
* **infra:** stop deploying unused Azure OpenAI, Search and Redis in recipe templates ([#642](https://github.com/yeongseon/azure-functions-cookbook-python/issues/642)) ([b895597](https://github.com/yeongseon/azure-functions-cookbook-python/commit/b895597a1745f3698e26a21e7f20bab3ae02926c))
* **langgraph-tool-use:** make pip install -e work and test every recipe install ([#647](https://github.com/yeongseon/azure-functions-cookbook-python/issues/647)) ([13e2aee](https://github.com/yeongseon/azure-functions-cookbook-python/commit/13e2aee7e4490780b172a9050981489e66635ba8))
* make Bicep Function plans consistently Linux-compatible for Python ([#391](https://github.com/yeongseon/azure-functions-cookbook-python/issues/391)) ([ea087b2](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ea087b27724f05c23fa2a030b90db084ceeecba4)), closes [#281](https://github.com/yeongseon/azure-functions-cookbook-python/issues/281)
* **mcp:** replace eval calculator and validate JSON-RPC tool arguments ([#450](https://github.com/yeongseon/azure-functions-cookbook-python/issues/450)) ([78e3d67](https://github.com/yeongseon/azure-functions-cookbook-python/commit/78e3d675f70e6f306842a7a624ad4a8576a0ed66))
* **observability-tracing:** drop non-ASCII or oversized tracestate before echoing it ([#652](https://github.com/yeongseon/azure-functions-cookbook-python/issues/652)) ([6e725ae](https://github.com/yeongseon/azure-functions-cookbook-python/commit/6e725aed9a1aef75d1bf53a950a3b8e98fe24361))
* **observability-tracing:** validate correlation id and stop logging query strings ([#633](https://github.com/yeongseon/azure-functions-cookbook-python/issues/633)) ([8684df8](https://github.com/yeongseon/azure-functions-cookbook-python/commit/8684df8250ac0e5f81b7550291ebbb847f4bca44))
* **openapi-inference:** let the Functions worker load the model-returning handlers ([#635](https://github.com/yeongseon/azure-functions-cookbook-python/issues/635)) ([9a8fe9f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/9a8fe9f688ee97661b4e330fdaebd31fb385eb87))
* **outbox:** make dispatch audit writes safe to replay ([#398](https://github.com/yeongseon/azure-functions-cookbook-python/issues/398)) ([670894a](https://github.com/yeongseon/azure-functions-cookbook-python/commit/670894af7b8b2c17ffe9f3692b3bfd7aa78cb96c)), closes [#360](https://github.com/yeongseon/azure-functions-cookbook-python/issues/360)
* **output-binding-vs-sdk:** create the queue and reject oversized tasks with 413 ([#657](https://github.com/yeongseon/azure-functions-cookbook-python/issues/657)) ([0c386fb](https://github.com/yeongseon/azure-functions-cookbook-python/commit/0c386fb68870d165331d72ef04961a4f2a54ca33))
* **queue-scheduled-dispatch:** skip invalid schedule entries instead of failing the run ([#658](https://github.com/yeongseon/azure-functions-cookbook-python/issues/658)) ([63daf5c](https://github.com/yeongseon/azure-functions-cookbook-python/commit/63daf5c4466fc308c7a04a1847b718590fdfb98a))
* **queues:** align SDK message encoding with the output binding example ([#407](https://github.com/yeongseon/azure-functions-cookbook-python/issues/407)) ([1cf714c](https://github.com/yeongseon/azure-functions-cookbook-python/commit/1cf714c0dc6f0f837de81799efa8b782db683869)), closes [#358](https://github.com/yeongseon/azure-functions-cookbook-python/issues/358)
* **recipes:** accept the MCP initialized notification over HTTP ([#410](https://github.com/yeongseon/azure-functions-cookbook-python/issues/410)) ([28e0610](https://github.com/yeongseon/azure-functions-cookbook-python/commit/28e06106497dfa370da00e81bba8a36697d0f436)), closes [#363](https://github.com/yeongseon/azure-functions-cookbook-python/issues/363)
* **recipes:** align the cold start warmup binding with its parameter ([#409](https://github.com/yeongseon/azure-functions-cookbook-python/issues/409)) ([414fc9c](https://github.com/yeongseon/azure-functions-cookbook-python/commit/414fc9c39ce0e748ba7a4406196c322c68868495)), closes [#362](https://github.com/yeongseon/azure-functions-cookbook-python/issues/362)
* **recipes:** close pending tool calls when the personal agent reaches its budget ([#411](https://github.com/yeongseon/azure-functions-cookbook-python/issues/411)) ([b6cc3d6](https://github.com/yeongseon/azure-functions-cookbook-python/commit/b6cc3d6396e52634e495c902b30617faed35cf84)), closes [#364](https://github.com/yeongseon/azure-functions-cookbook-python/issues/364)
* **recipes:** let the Functions worker load eleven recipes that failed to index ([#639](https://github.com/yeongseon/azure-functions-cookbook-python/issues/639)) ([91d56af](https://github.com/yeongseon/azure-functions-cookbook-python/commit/91d56af07938ec4e42047468701da28624c24e93))
* **recipes:** make JSON log fields reach the host log in 43 recipes ([#660](https://github.com/yeongseon/azure-functions-cookbook-python/issues/660)) ([bf91baa](https://github.com/yeongseon/azure-functions-cookbook-python/commit/bf91baaaf9757c6265f1122ab9dd2fb12a53195c))
* **recipes:** normalize Durable runtime status before lifecycle checks ([#401](https://github.com/yeongseon/azure-functions-cookbook-python/issues/401)) ([f643e15](https://github.com/yeongseon/azure-functions-cookbook-python/commit/f643e15388e2b5949d8ce325e04f42ac8b6d433e)), closes [#361](https://github.com/yeongseon/azure-functions-cookbook-python/issues/361)
* **recipes:** update Service Bus tuning to extension 5 settings ([#417](https://github.com/yeongseon/azure-functions-cookbook-python/issues/417)) ([d8e71f3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/d8e71f3ccf7cb8693eaf19f2c357ee39fa8c6a39)), closes [#378](https://github.com/yeongseon/azure-functions-cookbook-python/issues/378)
* **recipes:** use worker-supported types on trigger and output bindings ([#395](https://github.com/yeongseon/azure-functions-cookbook-python/issues/395)) ([810fff7](https://github.com/yeongseon/azure-functions-cookbook-python/commit/810fff732aeed57742a7092a861cc3eb2cdf7e6a)), closes [#379](https://github.com/yeongseon/azure-functions-cookbook-python/issues/379)
* **recipes:** validate initialized notification shape (jsonrpc, id, params) ([#423](https://github.com/yeongseon/azure-functions-cookbook-python/issues/423)) ([ced0a0a](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ced0a0a5ea421b283748ad299b8c8184c9f5455b)), closes [#422](https://github.com/yeongseon/azure-functions-cookbook-python/issues/422)
* **recipes:** validate trace context before propagating it ([#412](https://github.com/yeongseon/azure-functions-cookbook-python/issues/412)) ([33d083f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/33d083f5ba26dcf3fa7b41480796d11ac4c6b32f)), closes [#365](https://github.com/yeongseon/azure-functions-cookbook-python/issues/365)
* **scaffold-walkthrough-app:** reject the example webhook secret placeholder ([#634](https://github.com/yeongseon/azure-functions-cookbook-python/issues/634)) ([e657222](https://github.com/yeongseon/azure-functions-cookbook-python/commit/e657222882051b9f7d7a664ba91697e2acf58039))
* **scaffold:** generate recipe metadata that passes the repository guards ([#414](https://github.com/yeongseon/azure-functions-cookbook-python/issues/414)) ([f974710](https://github.com/yeongseon/azure-functions-cookbook-python/commit/f974710f97874b9ec4231a8513647d5091433517)), closes [#368](https://github.com/yeongseon/azure-functions-cookbook-python/issues/368)
* **scaffold:** include the generated function module in Hatch build metadata ([#413](https://github.com/yeongseon/azure-functions-cookbook-python/issues/413)) ([1639085](https://github.com/yeongseon/azure-functions-cookbook-python/commit/1639085f27ef72905bfb95396fd389e596167793)), closes [#367](https://github.com/yeongseon/azure-functions-cookbook-python/issues/367)
* **security-recipes:** stop trusting caller identity and unresolved Key Vault refs ([#632](https://github.com/yeongseon/azure-functions-cookbook-python/issues/632)) ([506b624](https://github.com/yeongseon/azure-functions-cookbook-python/commit/506b624ab223c1017b2ca8236ee72372f8e11647))
* **sqlalchemy-rest-pagination:** bound the item price to the column range ([#661](https://github.com/yeongseon/azure-functions-cookbook-python/issues/661)) ([edcf996](https://github.com/yeongseon/azure-functions-cookbook-python/commit/edcf9960b9f06507e76451aa6204af5024bf3fbc))
* **tests:** preserve local settings when running the Functions host fixture ([#392](https://github.com/yeongseon/azure-functions-cookbook-python/issues/392)) ([e7bbccb](https://github.com/yeongseon/azure-functions-cookbook-python/commit/e7bbccb0dd8bafb5c719b38c90d9ddef8b6b58a7)), closes [#366](https://github.com/yeongseon/azure-functions-cookbook-python/issues/366)
* **webhooks:** reject non-ASCII signature text without raising ([#405](https://github.com/yeongseon/azure-functions-cookbook-python/issues/405)) ([52bcb14](https://github.com/yeongseon/azure-functions-cookbook-python/commit/52bcb1443252df39b96d54dc594e5edc6662c37e)), closes [#356](https://github.com/yeongseon/azure-functions-cookbook-python/issues/356)
* **websocket-proxy:** stop logging the text of published messages ([#653](https://github.com/yeongseon/azure-functions-cookbook-python/issues/653)) ([3ccca9d](https://github.com/yeongseon/azure-functions-cookbook-python/commit/3ccca9d09e9f83755cafc0b4ecff5d77146e43d7))

## [0.5.0](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.4.2...v0.5.0) (2026-10-16)


### Features

* **recipes:** add a personal LangGraph agent with persistent memory ([#344](https://github.com/yeongseon/azure-functions-cookbook-python/issues/344)) ([34981f3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/34981f3f69d2354868932c232466d8bb8af2ae66)), closes [#343](https://github.com/yeongseon/azure-functions-cookbook-python/issues/343)

## [0.4.2](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.4.1...v0.4.2) (2026-10-14)


### Bug Fixes

* **examples:** make validation the model metadata source ([#339](https://github.com/yeongseon/azure-functions-cookbook-python/issues/339)) ([ea6354c](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ea6354c24a9492fb3950a8e755b8e1c055c58910))

## [0.4.1](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.4.0...v0.4.1) (2026-10-11)


### Bug Fixes

* **deps:** bump azure-functions from 1.22.1 to 1.25.0 ([#321](https://github.com/yeongseon/azure-functions-cookbook-python/issues/321)) ([782d942](https://github.com/yeongseon/azure-functions-cookbook-python/commit/782d942c16020df63c577e047281b13e1ab020c7))
* **deps:** bump the python-dependencies group with 10 updates ([#320](https://github.com/yeongseon/azure-functions-cookbook-python/issues/320)) ([e9945b3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/e9945b3e7c25042c8816df285bb5b844f42c3809))

## [0.4.0](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.3.2...v0.4.0) (2026-10-07)


### Features

* **python:** require Python 3.11 or newer ([#301](https://github.com/yeongseon/azure-functions-cookbook-python/issues/301)) ([f54642f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/f54642f24e6693f6bcfea75899e66e77697735df)), closes [#298](https://github.com/yeongseon/azure-functions-cookbook-python/issues/298)

## [0.3.2](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.3.1...v0.3.2) (2026-10-04)


### Bug Fixes

* **deps:** bump azure-functions-logging ([91b08ba](https://github.com/yeongseon/azure-functions-cookbook-python/commit/91b08baf2150d1c0b8f3c3ae5dfeb480c4fda77e))
* **deps:** bump azure-functions-logging from 0.12.0 to 0.12.1 in the python-dependencies group ([#284](https://github.com/yeongseon/azure-functions-cookbook-python/issues/284)) ([91b08ba](https://github.com/yeongseon/azure-functions-cookbook-python/commit/91b08baf2150d1c0b8f3c3ae5dfeb480c4fda77e))
* **examples:** import family packages directly in recipes ([#288](https://github.com/yeongseon/azure-functions-cookbook-python/issues/288)) ([80c2515](https://github.com/yeongseon/azure-functions-cookbook-python/commit/80c2515bbb1ece6f55269deee7c885da4f0b4726))
* **examples:** raise family dependency floors to working versions ([#287](https://github.com/yeongseon/azure-functions-cookbook-python/issues/287)) ([8789fbd](https://github.com/yeongseon/azure-functions-cookbook-python/commit/8789fbd3ac1edc50265491045f87f28d85fcacbd))
* **infra:** declare Linux plans in recipe Bicep files ([#290](https://github.com/yeongseon/azure-functions-cookbook-python/issues/290)) ([4f7a7a8](https://github.com/yeongseon/azure-functions-cookbook-python/commit/4f7a7a87f7ad699169f74f6dce73ad0d077ddcf8))

## [0.3.1](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.3.0...v0.3.1) (2026-10-02)


### Bug Fixes

* **auth-jwt:** accept role arrays during authorization ([#271](https://github.com/yeongseon/azure-functions-cookbook-python/issues/271)) ([2c64ecc](https://github.com/yeongseon/azure-functions-cookbook-python/commit/2c64ecc6a7f36a48584746a65cf3c81adb859ab8))

## [0.3.0](https://github.com/yeongseon/azure-functions-cookbook-python/compare/v0.2.0...v0.3.0) (2026-10-01)


### Features

* add recipe index and find_recipe helper ([#127](https://github.com/yeongseon/azure-functions-cookbook-python/issues/127)) ([178fcff](https://github.com/yeongseon/azure-functions-cookbook-python/commit/178fcff4e21f3d30ce4f66434b42e12bd2dd2dc5))
* **examples:** add doctor diagnostics endpoint recipe ([#59](https://github.com/yeongseon/azure-functions-cookbook-python/issues/59)) ([08b8f98](https://github.com/yeongseon/azure-functions-cookbook-python/commit/08b8f98b9d1027986297ccb895795d444b1e122b)), closes [#58](https://github.com/yeongseon/azure-functions-cookbook-python/issues/58)
* **examples:** add per-example recipe.yaml metadata ([#94](https://github.com/yeongseon/azure-functions-cookbook-python/issues/94)) ([e0d3806](https://github.com/yeongseon/azure-functions-cookbook-python/commit/e0d380671d24b6d46aac107d8ab3d6f6c83dd60d))
* **examples:** add scaffold walkthrough recipe ([#61](https://github.com/yeongseon/azure-functions-cookbook-python/issues/61)) ([78747d3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/78747d3ec0dd4197794af3023cc7c27b9fa940a2)), closes [#60](https://github.com/yeongseon/azure-functions-cookbook-python/issues/60) [#50](https://github.com/yeongseon/azure-functions-cookbook-python/issues/50)
* **examples:** dogfood durable-graph, knowledge, and langgraph tool-use recipes ([#100](https://github.com/yeongseon/azure-functions-cookbook-python/issues/100)) ([cf47696](https://github.com/yeongseon/azure-functions-cookbook-python/commit/cf476967cfb824e3c651124d3512a1169adb3e9c)), closes [#50](https://github.com/yeongseon/azure-functions-cookbook-python/issues/50)
* **recipes:** support multi-term keyword search in find_recipe ([#141](https://github.com/yeongseon/azure-functions-cookbook-python/issues/141)) ([5703f08](https://github.com/yeongseon/azure-functions-cookbook-python/commit/5703f0870292e8289ac80d4b7f02a2fa7af1db83))


### Bug Fixes

* add conservative version bounds to optional dependencies ([#125](https://github.com/yeongseon/azure-functions-cookbook-python/issues/125)) ([9eeeac0](https://github.com/yeongseon/azure-functions-cookbook-python/commit/9eeeac0fe1291bcf20fd94960daca901f8edd7c2))
* all tests passing — add missing deps, fix API compat, remove broken SignalR examples ([#40](https://github.com/yeongseon/azure-functions-cookbook-python/issues/40)) ([edbcfcd](https://github.com/yeongseon/azure-functions-cookbook-python/commit/edbcfcd426d6e688570c61c0040acc4965fb5e33))
* **async_job_lifecycle:** place [@validate](https://github.com/validate)_http below [@app](https://github.com/app).durable_client_input so validation runs ([496c0c3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/496c0c383f3b88ba2a145db603a8083fc5e0b71b))
* **build:** fail make doctor when checks fail ([#260](https://github.com/yeongseon/azure-functions-cookbook-python/issues/260)) ([95bf85a](https://github.com/yeongseon/azure-functions-cookbook-python/commit/95bf85a90b7d8cb95fdff4ae3fa2037329e6a8cc))
* **ci:** pin a mutable action, adopt the pin linter, correct release wording and stale inputs ([#237](https://github.com/yeongseon/azure-functions-cookbook-python/issues/237)) ([661d4bb](https://github.com/yeongseon/azure-functions-cookbook-python/commit/661d4bb733f5ac6a1c405353ca344286c5fd0a62))
* **ci:** remove global --cov from addopts; add dedicated smoke/e2e hatch scripts ([ea928bc](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ea928bc17930506ef7b503c2a4241cbcef93dbe8))
* **ci:** remove global --cov from addopts; add dedicated smoke/e2e hatch scripts ([ea928bc](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ea928bc17930506ef7b503c2a4241cbcef93dbe8))
* **ci:** remove global --cov from addopts; add smoke/e2e hatch scripts ([1086b10](https://github.com/yeongseon/azure-functions-cookbook-python/commit/1086b103db551b63e7beaf84bbc42e035e77cf6e))
* **ci:** stop the changed-file format gate failing open ([#234](https://github.com/yeongseon/azure-functions-cookbook-python/issues/234)) ([f4c5102](https://github.com/yeongseon/azure-functions-cookbook-python/commit/f4c5102c48a09309f825dc65bf6bbf58204395de))
* **compat:** deprecate Python 3.10 ahead of its removal ([#259](https://github.com/yeongseon/azure-functions-cookbook-python/issues/259)) ([0c38fb3](https://github.com/yeongseon/azure-functions-cookbook-python/commit/0c38fb333142258e1dd8c8e8bdefa3ff44a57ae6))
* completely remove azure_functions_knowledge dead code from tracked files ([ca14d44](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ca14d443bdd6f9db22dd64dc78aba38ac7d19aae))
* db_input_output use proper [@db](https://github.com/db).inject_reader decorator pattern ([bda68e2](https://github.com/yeongseon/azure-functions-cookbook-python/commit/bda68e23a8d12b6bae07b82116d764c84c540f2b))
* declare wheel packages explicitly for hatchling ([7a2e936](https://github.com/yeongseon/azure-functions-cookbook-python/commit/7a2e93627ccc51bb363fd9b05f2a1da906554a70))
* declare wheel packages explicitly for hatchling ([8d6ebe1](https://github.com/yeongseon/azure-functions-cookbook-python/commit/8d6ebe1b23950b3b9a7823a72a3c4d27d1b68122))
* **deps:** use unsuffixed azure-functions-openapi dep name ([3567f8b](https://github.com/yeongseon/azure-functions-cookbook-python/commit/3567f8b78b7220bb5ca8c3d37f70809e3f01afa7))
* **examples:** adapt db_input_output bare-array OpenAPI response ([#158](https://github.com/yeongseon/azure-functions-cookbook-python/issues/158)) ([075fa3a](https://github.com/yeongseon/azure-functions-cookbook-python/commit/075fa3a82d78bff112560107524a880cffd09e8b))
* **examples:** add context: func.Context to [@with](https://github.com/with)_context handlers ([#169](https://github.com/yeongseon/azure-functions-cookbook-python/issues/169)) ([33d4a7f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/33d4a7ff41d2af87dba01252554d47dc63f45e34)), closes [#168](https://github.com/yeongseon/azure-functions-cookbook-python/issues/168)
* **examples:** restore active [@validate](https://github.com/validate)_http on binding-composed handlers ([#143](https://github.com/yeongseon/azure-functions-cookbook-python/issues/143)) ([9556a28](https://github.com/yeongseon/azure-functions-cookbook-python/commit/9556a28f20f90d228d61a2dec53842854cb1a0f7))
* **full-stack-crud-api:** package the flat-layout modules ([#262](https://github.com/yeongseon/azure-functions-cookbook-python/issues/262)) ([aee06c9](https://github.com/yeongseon/azure-functions-cookbook-python/commit/aee06c9f0b1e2268365174f30818d5b85bebb7eb))
* **langgraph:** pass required name to register() in agent examples ([#121](https://github.com/yeongseon/azure-functions-cookbook-python/issues/121)) ([0f7cbe4](https://github.com/yeongseon/azure-functions-cookbook-python/commit/0f7cbe4d36406af43bc34c4c508dfa958a8d86d5))
* make langgraph_agent and db_input_output resilient to optional deps ([3a6b15a](https://github.com/yeongseon/azure-functions-cookbook-python/commit/3a6b15a635cae28b77a0d8ef9ff5320ada8ce7f0))
* migrate scaffold_walkthrough_app to openapi 0.24 requests=/responses= ([#212](https://github.com/yeongseon/azure-functions-cookbook-python/issues/212)) ([586a0be](https://github.com/yeongseon/azure-functions-cookbook-python/commit/586a0be94445cd6bd952f8e5ebd24fedb773bbf2))
* **packaging:** ship the cookbook package in the wheel ([#261](https://github.com/yeongseon/azure-functions-cookbook-python/issues/261)) ([674e4fa](https://github.com/yeongseon/azure-functions-cookbook-python/commit/674e4fa6fcce9b6b75d7f2ff8447c667de7462eb))
* remove the uv.lock reintroduced by [#219](https://github.com/yeongseon/azure-functions-cookbook-python/issues/219) ([#243](https://github.com/yeongseon/azure-functions-cookbook-python/issues/243)) ([723365f](https://github.com/yeongseon/azure-functions-cookbook-python/commit/723365ffe16f4938bf972eb30ce1babfb953688c)), closes [#242](https://github.com/yeongseon/azure-functions-cookbook-python/issues/242)
* remove unpublished dependency, stale SignalR refs, add missing smoke tests ([1b84c61](https://github.com/yeongseon/azure-functions-cookbook-python/commit/1b84c61f74bc44a08460c51fc276e84b0246e738))
* resolve hatchling wheel build failure blocking docs deployment ([7a2e936](https://github.com/yeongseon/azure-functions-cookbook-python/commit/7a2e93627ccc51bb363fd9b05f2a1da906554a70))
* **templates:** prefill Conventional Commit prefixes in issue forms ([#239](https://github.com/yeongseon/azure-functions-cookbook-python/issues/239)) ([804cde0](https://github.com/yeongseon/azure-functions-cookbook-python/commit/804cde0846de9e9116395e365efcf8fab714a5f0))
* **tests:** assert version format instead of a hardcoded literal ([#90](https://github.com/yeongseon/azure-functions-cookbook-python/issues/90)) ([ccc5c44](https://github.com/yeongseon/azure-functions-cookbook-python/commit/ccc5c44a22095b14be8b266ceef2363e155b74a5)), closes [#89](https://github.com/yeongseon/azure-functions-cookbook-python/issues/89)
* **websocket-proxy:** keep the context parameter visible to with_context ([#264](https://github.com/yeongseon/azure-functions-cookbook-python/issues/264)) ([8f0e939](https://github.com/yeongseon/azure-functions-cookbook-python/commit/8f0e9390f5549ef77e5b8ea912f456450798003a))

## Changelog

All notable changes to this project will be documented in this file.

### Bug Fixes

- Completely remove azure_functions_knowledge dead code from tracked files 
- Db_input_output use proper @db.inject_reader decorator pattern 
- Make langgraph_agent and db_input_output resilient to optional deps 
- Remove unpublished dependency, stale SignalR refs, add missing smoke tests 
- All tests passing — add missing deps, fix API compat, remove broken SignalR examples (#40) 
- *(ci)* Remove global --cov from addopts; add dedicated smoke/e2e hatch scripts 
- *(ci)* Remove global --cov from addopts; add smoke/e2e hatch scripts 
- Resolve hatchling wheel build failure blocking docs deployment 
- *(deps)* Use unsuffixed azure-functions-openapi dep name 
- Declare wheel packages explicitly for hatchling 

### Documentation

- Add ecosystem coverage status and fix example counts (#77) 
- *(diagram)* Add category overview flowcharts to pattern index pages (#79) 
- Add llms.txt for AI-assistant discoverability (#84) 
- Add 'For AI Coding Assistants' section pointing to llms.txt (#71) 
- *(examples)* Fix phantom azfunc-scaffold references in walkthrough recipe (#63) 
- *(agents)* Standardize AGENTS.md and remove duplicate AGENT.md (#52) 
- Reflect dogfood role — cookbook exercises the full toolkit 
- Fix README titles and add doc site links for all 75 examples 
- Fix stale try/except prose in rag-knowledge-api docs and README 
- Update DESIGN.md category table to reflect 75 examples and current state 
- Fix stale recipe count and examples/README mapping reference 
- Remove stale azure-functions-knowledge-python refs, sync examples/README.md to 75 examples 
- Remove broken SignalR links after example deletion 

### Features

- *(examples)* Add scaffold walkthrough recipe (#61) 
- *(examples)* Add doctor diagnostics endpoint recipe (#59) 

### Miscellaneous Tasks

- *(deps)* Bump github/codeql-action/analyze from 4.36.2 to 4.37.0 (#68) 
- *(deps)* Bump github/codeql-action/init from 4.36.2 to 4.37.0 (#69) 
- *(deps)* Bump actions/setup-python from 6.2.0 to 6.3.0 (#65) 
- *(deps)* Bump actions/stale from 10.3.0 to 10.4.0 (#67) 
- *(ci)* Pin external actions to commit SHAs and document policy (#54) 
- *(deps)* Bump actions/checkout from 6 to 7 (#49) 
- *(deps)* Bump codecov/codecov-action from 6.0.0 to 7.0.0 (#48) 
- *(deps)* Bump github/codeql-action from 4.35.2 to 4.36.2 (#47) 
- *(deps)* Bump actions/stale from 10.2.0 to 10.3.0 (#44) 
- Unpin bandit, mypy, ruff dev deps - use latest compatible versions 
- *(deps)* Bump ruff from 0.15.10 to 0.15.12 
- *(deps)* Bump actions/setup-node from 6.3.0 to 6.4.0 
- *(deps)* Bump mypy from 1.20.0 to 1.20.2 
- *(deps)* Bump actions/upload-pages-artifact from 4 to 5 
- *(deps)* Bump github/codeql-action from 4.35.1 to 4.35.2 

### Other

- Bump version to 0.1.3 

### Refactor

- *(tests)* Extract shared import-isolation harness (#82) 
- *(tests)* Assert __version__ against importlib.metadata (#57) 

### Testing

- Enforce 95% coverage gate on the default test run (#80) 
- Raise coverage to 95%+ and enforce via AGENTS.md and pyproject.toml 

### Bug Fixes

- Oracle review — fix doc-example mismatches, stale paths, add 9 new patterns 
- Address Oracle review — correct docs, IaC, code, and tests 
- Correct EasyAuth principal structure, JWT claims, and auth recipe docs 

### Documentation

- Standardize ecosystem table in README 

### Features

- Add testing guide, service matrix, 5 AI/ML recipes, IaC templates (Bicep+Terraform) for all recipes 
- Big-bang cookbook expansion — 62 pattern recipes, 14 categories, 3-layer docs structure 
- Add cookbook recipes for db, langgraph, and scaffold 
- Add auth recipes (EasyAuth, JWT validation, multi-tenant) and production hardening 

### Miscellaneous Tasks

- *(deps)* Bump actions/setup-python from 5 to 6 
- *(deps)* Bump actions/setup-node from 4.4.0 to 6.3.0 
- *(deps)* Bump actions/upload-pages-artifact from 3 to 4 
- *(deps)* Bump actions/github-script from 8.0.0 to 9.0.0 
- *(deps)* Bump actions/upload-artifact from 7.0.0 to 7.0.1 
- *(deps)* Bump actions/deploy-pages from 4 to 5 
- *(deps)* Bump actions/checkout from 4 to 6 
- Update repo references for azure-functions-{feature}-python naming convention 
- Add llms.txt, llms-full.txt and bump ruff/mypy (#23) 
- *(deps)* Bump anchore/sbom-action from 0.23.1 to 0.24.0 (#11) 
- *(deps)* Bump github/codeql-action from 4.33.0 to 4.35.1 (#13) 
- *(deps)* Bump codecov/codecov-action from 5.5.3 to 6.0.0 (#14) 
- *(deps)* Bump mypy from 1.19.1 to 1.20.0 (#17) 
- Remove unused PyPI publish workflow 

### Bug Fixes

- Repair broken recipe links in index.md and configuration.md 
- Exclude e2e/smoke from default test run, add local.settings.json to gitignore, deduplicate import helper 

### Documentation

- Replace pip install -r requirements.txt with pip install -e . in all example READMEs 
- Add A/B/C production shapes, IaC snippets, and pyproject.toml deployment path 
- Replace architecture descriptions with mermaid diagrams 
- Add mermaid support to mkdocs configuration 
- Add configuration.md, api.md and update mkdocs nav 

### Features

- Add E2E test infrastructure with Azurite + func host 
- Overhaul cookbook with 28 production-quality examples 

### Miscellaneous Tasks

- Release v0.1.2 
- Standardize .gitignore format (#6) 
- Fix repo consistency issues (LICENSE, CI workflow, coverage threshold, ruff version, pre-commit, codecov, SBOM, CodeQL) (#5) 
- *(deps)* Bump ruff from 0.15.5 to 0.15.6 (#4) 
- *(deps)* Update mkdocstrings[python] requirement from <1.0 to <2.0 (#1) 
- *(deps)* Bump anchore/sbom-action from 0.23.0 to 0.23.1 (#3) 
- Enforce coverage fail_under = 95 in pyproject.toml 
- Add keywords to pyproject.toml 
- Add AGENTS.md, Typing classifier, test_public_api, Dev Status 4-Beta, .venv-review in .gitignore 
- Add missing workflows and unify CI patterns 

### Refactor

- Restructure all 28 examples to Blueprint pattern 

### Bug Fixes

- Remove github_actions ecosystem from dependabot config 

### Documentation

- Overhaul documentation to production quality 
- Sync translated READMEs (ko, ja, zh-CN) with English 
- Add Ecosystem section for cross-repo navigation 
- Add example-first design section to PRD 
- Improve architecture, index, and recipes with expanded content 
- Elevate documentation to production quality 
- Add translated READMEs (ko, ja, zh-CN) 
- *(readme)* Rewrite README to match ecosystem structure 
- *(readme)* Add Microsoft trademark disclaimer 

### Features

- Add 5 runnable example projects with smoke tests 

### Miscellaneous Tasks

- Add MkDocs GitHub Pages deploy workflow 
- Unify forbid-korean hook targets 
- Use trusted publishing for cookbook releases 
- Initialize cookbook repository 

### Other

- Bump version to 0.1.1 

### Styling

- Unify tooling — remove black, standardize pre-commit and Makefile 
<!-- generated by git-cliff -->

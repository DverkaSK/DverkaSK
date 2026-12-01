// Всё содержимое резюме. Правится только этот файл, разметку трогать не нужно.
// Общие поля (имя, контакты, образование, языки) — сверху; variants — три варианта резюме,
// каждый со своей ролью, «О кандидате», опытом и навыками. Текстовое поле — { ru, en } или строка, общая для обоих языков.
window.CV = {
  "name": {
    "ru": "Дорохин Игорь",
    "en": "Igor Dorokhin"
  },
  "meta": [
    {
      "ru": "Москва",
      "en": "Moscow, Russia"
    },
    {
      "text": "dverkask@gmail.com",
      "href": "mailto:dverkask@gmail.com"
    },
    {
      "text": "Telegram @DverkaSK",
      "href": "https://t.me/DverkaSK"
    },
    {
      "text": "github.com/DverkaSK",
      "href": "https://github.com/DverkaSK"
    },
    {
      "ru": "Гибрид / удалённо",
      "en": "Hybrid / remote"
    }
  ],
  "education": [
    {
      "school": {
        "ru": "НИЯУ МИФИ",
        "en": "MEPhI (National Research Nuclear University)"
      },
      "degree": {
        "ru": "магистратура, 09.04.04 Программная инженерия (разработка ПО)",
        "en": "Master's, 09.04.04 Software Engineering (software development)"
      },
      "years": "2026 — 2028"
    },
    {
      "school": {
        "ru": "РУТ (МИИТ), ИУЦТ",
        "en": "Russian University of Transport (MIIT)"
      },
      "degree": {
        "ru": "бакалавриат, 09.03.02 Информационные системы и технологии",
        "en": "Bachelor's, 09.03.02 Information Systems and Technologies"
      },
      "years": "2022 — 2026"
    },
    {
      "school": {
        "ru": "РУТ (МИИТ), ИУЦТ",
        "en": "Russian University of Transport (MIIT)"
      },
      "degree": {
        "ru": "цифровая кафедра: «Аналитик данных» (ИИ и машинное обучение)",
        "en": "professional retraining: Data Analyst (AI and machine learning)"
      },
      "years": "2025 — 2026"
    }
  ],
  "languages": [
    {
      "name": {
        "ru": "русский",
        "en": "Russian"
      },
      "level": {
        "ru": "родной",
        "en": "native"
      }
    },
    {
      "name": {
        "ru": "английский",
        "en": "English"
      },
      "level": {
        "ru": "B2 (Upper-Intermediate)",
        "en": "B2 (Upper-Intermediate)"
      }
    }
  ],
  "variants": {
    "java": {
      "label": {
        "ru": "Java Backend",
        "en": "Java Backend"
      },
      "file": {
        "ru": "Дорохин_Игорь_Java_Backend",
        "en": "Dorokhin_Igor_Java_Backend"
      },
      "role": {
        "ru": "Middle Java Backend Developer · Spring Boot · AI / LLM",
        "en": "Middle Java Backend Developer · Spring Boot · AI / LLM"
      },
      "about": {
        "ru": [
          "Более 3 лет коммерческой разработки на Java / Spring Boot в InsurTech/FinTech. Делаю микросервисную платформу актуарных расчётов и регуляторной отчётности для НПФ, страховых компаний и банков: аудит и безопасность, оркестрация расчётов, интеграции через Kafka, LLM-функции. Сам довожу сервисы до продакшена: CI/CD, Docker, мониторинг.",
          "Профессионально работаю с LLM: понимаю, когда LLM не нужна и хватит регулярки или детерминированного алгоритма, проектирую системы с LLM (RAG, tool calling, structured output, MCP, агенты с ретраями, фолбэками, гардрейлами и бюджетами), запускаю локальные модели (Ollama, vLLM, квантизация), оцениваю качество через LLM-as-judge и регрессионные тесты и защищаю от prompt injection. Каждый день работаю в Claude Code."
        ],
        "en": [
          "3+ years of commercial Java / Spring Boot development in InsurTech/FinTech. I build a microservice platform for actuarial calculations and regulatory reporting used by pension funds, insurers and banks: audit and security, calculation orchestration, Kafka integrations, LLM features. I take services all the way to production: CI/CD, Docker, monitoring.",
          "I work with LLMs professionally: I can tell when an LLM isn't needed and a regex or a deterministic algorithm will do, design systems with LLMs (RAG, tool calling, structured output, MCP, agents with retries, fallbacks, guardrails and budgets), run local models (Ollama, vLLM, quantization), evaluate quality with LLM-as-judge and regression tests, and defend against prompt injection. I use Claude Code every day."
        ]
      },
      "jobs": [
        {
          "title": {
            "ru": "Java Backend Developer",
            "en": "Java Backend Developer"
          },
          "company": {
            "ru": "RTL Consulting (бывш. SAS Enterprise)",
            "en": "RTL Consulting (formerly SAS Enterprise)"
          },
          "period": {
            "ru": "Сентябрь 2023 — настоящее время",
            "en": "September 2023 — present"
          },
          "summary": {
            "ru": "Платформа актуарных расчётов и отчётности по МСФО 17 для НПФ, страховых компаний и банков. Среди клиентов — СберНПФ, ВТБ, Газфонд ПН, Благосостояние и Ренессанс страхование. Стек: Java 17, Spring Boot 3, PostgreSQL, Kafka, Keycloak, ClickHouse, MongoDB, Vault, Kubernetes, Python.",
            "en": "Platform for actuarial calculations and IFRS 17 reporting for pension funds, insurers and banks. Clients include SberNPF, VTB, Gazfond, Blagosostoyanie and Renaissance Insurance. Stack: Java 17, Spring Boot 3, PostgreSQL, Kafka, Keycloak, ClickHouse, MongoDB, Vault, Kubernetes, Python."
          },
          "groups": [
            {
              "title": {
                "ru": "AI / LLM",
                "en": "AI / LLM"
              },
              "items": {
                "ru": [
                  "С нуля сделал RAG-ассистента по инструкциям платформы и CRM: Python, FastAPI, LangChain, локальная LLM в Ollama, pgvector. Разбор docx и Markdown на чанки с картинками, гибридный поиск, ответы только по документам со ссылками на источники и отказ, если ответа нет",
                  "Java-клиент к LLM для сервисов платформы: ретраи с backoff, таймауты, обработка rate limit, каскад от маленькой модели к большой, structured output и tool calling, фолбэк без LLM",
                  "Развёртывание на GPU в Docker Compose, метрики токенов и задержки в Prometheus и Grafana, регрессионный набор вопросов с LLM-as-judge, нагрузочные тесты на k6"
                ],
                "en": [
                  "Built a RAG assistant from scratch for the platform and CRM manuals: Python, FastAPI, LangChain, a local LLM in Ollama, pgvector. docx and Markdown split into chunks with images, hybrid search, answers strictly from the documents with source links, and a refusal when there is no answer",
                  "Java LLM client for platform services: retries with backoff, timeouts, rate-limit handling, cascading from a small model to a larger one, structured output and tool calling, a non-LLM fallback",
                  "GPU deployment in Docker Compose, token and latency metrics in Prometheus and Grafana, a regression question set scored with LLM-as-judge, k6 load tests"
                ]
              }
            },
            {
              "title": {
                "ru": "Audit & Security",
                "en": "Audit & Security"
              },
              "items": {
                "ru": [
                  "Спроектировал журнал аудита с нуля (Spring AOP, фильтры, потоковый экспорт CSV/XLSX) и вынес его в отдельный сервис с общей библиотекой на Kafka. При росте до миллионов записей перевёл его с PostgreSQL на ClickHouse, выборки ускорились в 3 раза",
                  "Интеграция с SIEM (сессии Keycloak, неуспешные входы, админ-события), секреты 5 сервисов в HashiCorp Vault, проверка по OWASP Top 10 и защита от SQL-инъекций в динамических запросах"
                ],
                "en": [
                  "Designed the audit log from scratch (Spring AOP, filters, streaming CSV/XLSX export) and moved it into a dedicated service with a shared Kafka library. When it grew to millions of records, moved it from PostgreSQL to ClickHouse, making queries about 3x faster",
                  "SIEM integration (Keycloak sessions, failed logins, admin events), secrets of 5 services in HashiCorp Vault, OWASP Top 10 checks and SQL injection protection in dynamic queries"
                ]
              }
            },
            {
              "title": {
                "ru": "Calculations & Integrations",
                "en": "Calculations & Integrations"
              },
              "items": {
                "ru": [
                  "Цепочки расчётов в оркестраторе по графу зависимостей (DAG): независимые калькуляторы идут параллельно, зависимые запускаются по готовности входных данных, есть отмена и общий статус",
                  "Перевёл сервис интеграций на Quarkus, выгрузка во внешние БД через Kafka, документы с вложенным JSON перенёс в MongoDB. Отчёты на JasperReports и Apache POI, глобальный поиск на Elasticsearch"
                ],
                "en": [
                  "Calculation chains in the orchestrator driven by a dependency graph (DAG): independent calculators run in parallel, dependent ones start once their inputs are ready, with cancellation and overall status",
                  "Migrated the integration service to Quarkus, export to external databases over Kafka, moved deeply nested JSON documents to MongoDB. Reports with JasperReports and Apache POI, global search on Elasticsearch"
                ]
              }
            },
            {
              "title": {
                "ru": "DevOps & Quality",
                "en": "DevOps & Quality"
              },
              "items": {
                "ru": [
                  "Разделял монолит на микросервисы с переходом с Java 8 на Java 17 и Spring Boot 3. CI/CD в GitLab CI с автодеплоем в Kubernetes, мониторинг и алерты в Prometheus и Grafana, интеграционные тесты на Testcontainers и WireMock"
                ],
                "en": [
                  "Split the monolith into microservices while moving from Java 8 to Java 17 and Spring Boot 3. GitLab CI/CD with automated deployment to Kubernetes, Prometheus and Grafana monitoring and alerts, integration tests with Testcontainers and WireMock"
                ]
              }
            }
          ]
        }
      ],
      "skills": [
        {
          "label": {
            "ru": "Backend",
            "en": "Backend"
          },
          "items": "Java 17+ (OOP, design patterns), Kotlin, Spring Boot 3, Spring Data JPA / Hibernate, Spring Security (OAuth2/OIDC), Spring AOP, Spring Cloud, Quarkus, REST, OpenAPI / Swagger, MapStruct, Lombok, Go"
        },
        {
          "label": {
            "ru": "AI / LLM",
            "en": "AI / LLM"
          },
          "items": {
            "ru": "RAG, LangChain, Ollama, vLLM, pgvector, эмбеддинги, tool calling, structured output, MCP, LLM-as-judge, промпт-инжиниринг, Claude Code, Python",
            "en": "RAG, LangChain, Ollama, vLLM, pgvector, embeddings, tool calling, structured output, MCP, LLM-as-judge, prompt engineering, Claude Code, Python"
          }
        },
        {
          "label": {
            "ru": "Data",
            "en": "Data"
          },
          "items": {
            "ru": "PostgreSQL, SQL, Liquibase, ClickHouse, MongoDB, Elasticsearch, Redis, S3/MinIO",
            "en": "PostgreSQL, SQL, Liquibase, ClickHouse, MongoDB, Elasticsearch, Redis, S3/MinIO"
          }
        },
        {
          "label": {
            "ru": "Infrastructure",
            "en": "Infrastructure"
          },
          "items": "Git, Gradle, Kafka, Keycloak, HashiCorp Vault, Docker / Docker Compose, Kubernetes, GitLab CI, GitHub Actions, Prometheus / Micrometer, Grafana, SIEM, Nginx, Linux / Bash"
        },
        {
          "label": {
            "ru": "Testing",
            "en": "Testing"
          },
          "items": "JUnit 5, Mockito, Testcontainers, WireMock, JaCoCo, k6"
        }
      ]
    },
    "fullstack": {
      "label": {
        "ru": "Fullstack",
        "en": "Fullstack"
      },
      "file": {
        "ru": "Дорохин_Игорь_Fullstack",
        "en": "Dorokhin_Igor_Fullstack"
      },
      "role": {
        "ru": "Middle Fullstack Developer · Java / Spring + React · AI / LLM",
        "en": "Middle Fullstack Developer · Java / Spring + React · AI / LLM"
      },
      "about": {
        "ru": [
          "Fullstack-разработчик с упором на backend: более 3 лет коммерческой разработки на Java / Spring Boot, на фронтенде пишу на React и TypeScript. Работаю в InsurTech/FinTech над платформой актуарных расчётов и отчётности для НПФ, страховых компаний и банков. Обычно делаю фичу целиком: схема БД, REST/SSE API, Kafka, React-интерфейс.",
          "Профессионально работаю с LLM: понимаю, когда LLM не нужна и хватит регулярки или детерминированного алгоритма, проектирую системы с LLM (RAG, tool calling, structured output, MCP, агенты с ретраями, фолбэками, гардрейлами и бюджетами), запускаю локальные модели (Ollama, vLLM, квантизация), оцениваю качество через LLM-as-judge и регрессионные тесты и защищаю от prompt injection. Каждый день работаю в Claude Code."
        ],
        "en": [
          "Fullstack developer with a backend focus: 3+ years of commercial Java / Spring Boot development, React and TypeScript on the frontend. I work in InsurTech/FinTech on a platform for actuarial calculations and reporting for pension funds, insurers and banks. I usually ship a feature end to end: database schema, REST/SSE API, Kafka, React UI.",
          "I work with LLMs professionally: I can tell when an LLM isn't needed and a regex or a deterministic algorithm will do, design systems with LLMs (RAG, tool calling, structured output, MCP, agents with retries, fallbacks, guardrails and budgets), run local models (Ollama, vLLM, quantization), evaluate quality with LLM-as-judge and regression tests, and defend against prompt injection. I use Claude Code every day."
        ]
      },
      "jobs": [
        {
          "company": {
            "ru": "RTL Consulting (бывш. SAS Enterprise)",
            "en": "RTL Consulting (formerly SAS Enterprise)"
          },
          "period": {
            "ru": "Сентябрь 2023 — настоящее время",
            "en": "September 2023 — present"
          },
          "title": {
            "ru": "Fullstack / Backend Developer",
            "en": "Fullstack / Backend Developer"
          },
          "summary": {
            "ru": "Платформа актуарных расчётов и отчётности по МСФО 17 для НПФ, страховых компаний и банков. Среди клиентов — СберНПФ, ВТБ, Газфонд ПН, Благосостояние и Ренессанс страхование. Backend: Java 17, Spring Boot 3, PostgreSQL, Kafka, Keycloak, Elasticsearch, Kubernetes, Python. Frontend: React 18, TypeScript, MUI.",
            "en": "Platform for actuarial calculations and IFRS 17 reporting for pension funds, insurers and banks. Clients include SberNPF, VTB, Gazfond, Blagosostoyanie and Renaissance Insurance. Backend: Java 17, Spring Boot 3, PostgreSQL, Kafka, Keycloak, Elasticsearch, Kubernetes, Python. Frontend: React 18, TypeScript, MUI."
          },
          "groups": [
            {
              "title": {
                "ru": "AI / LLM",
                "en": "AI / LLM"
              },
              "items": {
                "ru": [
                  "С нуля сделал RAG-ассистента по инструкциям платформы и CRM: Python, FastAPI, LangChain, локальная LLM в Ollama, pgvector. Разбор docx и Markdown на чанки с картинками, гибридный поиск, ответы только по документам со ссылками на источники и отказ, если ответа нет",
                  "Чат-интерфейс ассистента на React: стриминг ответов, показ источников и неуверенности модели, фолбэк на обычный поиск при недоступности LLM",
                  "Развёртывание на GPU в Docker Compose, метрики токенов и задержки в Prometheus и Grafana, регрессионный набор вопросов с LLM-as-judge, нагрузочные тесты на k6"
                ],
                "en": [
                  "Built a RAG assistant from scratch for the platform and CRM manuals: Python, FastAPI, LangChain, a local LLM in Ollama, pgvector. docx and Markdown split into chunks with images, hybrid search, answers strictly from the documents with source links, and a refusal when there is no answer",
                  "React chat UI for the assistant: streamed answers, sources and model uncertainty shown to the user, fallback to regular search when the LLM is unavailable",
                  "GPU deployment in Docker Compose, token and latency metrics in Prometheus and Grafana, a regression question set scored with LLM-as-judge, k6 load tests"
                ]
              }
            },
            {
              "title": {
                "ru": "Frontend (React)",
                "en": "Frontend (React)"
              },
              "items": {
                "ru": [
                  "Уведомления в реальном времени на SSE: колокольчик со счётчиком непрочитанных, одно соединение на вкладку, статус прочтения и фильтры",
                  "Глобальный поиск на Elasticsearch с подсветкой совпадений и настройкой индексации в админке; переиспользуемая таблица с серверной пагинацией для журнала аудита и CRM"
                ],
                "en": [
                  "Real-time notifications over SSE: header bell with an unread counter, one connection per tab, read status and filters",
                  "Global Elasticsearch search with match highlighting and indexing settings in the admin panel; reusable server-paginated table adopted by the audit log and CRM"
                ]
              }
            },
            {
              "title": {
                "ru": "Backend (Java / Spring)",
                "en": "Backend (Java / Spring)"
              },
              "items": {
                "ru": [
                  "Спроектировал журнал аудита с нуля (Spring AOP, фильтры, потоковый экспорт CSV/XLSX) и вынес его в отдельный сервис с общей библиотекой на Kafka. При росте до миллионов записей перевёл его с PostgreSQL на ClickHouse, выборки ускорились в 3 раза",
                  "Цепочки расчётов по графу зависимостей (DAG) с параллельным запуском и отменой; отчёты на JasperReports и Apache POI; Keycloak (OAuth2/OIDC) и секреты в Vault"
                ],
                "en": [
                  "Designed the audit log from scratch (Spring AOP, filters, streaming CSV/XLSX export) and moved it into a dedicated service with a shared Kafka library. When it grew to millions of records, moved it from PostgreSQL to ClickHouse, making queries about 3x faster",
                  "Calculation chains driven by a dependency graph (DAG) with parallel execution and cancellation; JasperReports and Apache POI reports; Keycloak (OAuth2/OIDC) and secrets in Vault"
                ]
              }
            },
            {
              "title": {
                "ru": "DevOps & Quality",
                "en": "DevOps & Quality"
              },
              "items": {
                "ru": [
                  "Разделял монолит на микросервисы с переходом с Java 8 на Java 17 и Spring Boot 3. CI/CD в GitLab CI с автодеплоем в Kubernetes, мониторинг и алерты в Prometheus и Grafana, интеграционные тесты на Testcontainers и WireMock"
                ],
                "en": [
                  "Split the monolith into microservices while moving from Java 8 to Java 17 and Spring Boot 3. GitLab CI/CD with automated deployment to Kubernetes, Prometheus and Grafana monitoring and alerts, integration tests with Testcontainers and WireMock"
                ]
              }
            }
          ]
        }
      ],
      "skills": [
        {
          "label": {
            "ru": "Frontend",
            "en": "Frontend"
          },
          "items": "JavaScript (ES2020+), React 18–19, TypeScript, MUI, Tailwind, Vite, Axios, SSE, HTML / CSS, Rsbuild, ESLint"
        },
        {
          "label": {
            "ru": "Backend",
            "en": "Backend"
          },
          "items": "Java 17+ (OOP, design patterns), Kotlin, Spring Boot 3, Spring Data JPA / Hibernate, Spring Security, Spring Cloud, Quarkus, REST, MapStruct, Go"
        },
        {
          "label": {
            "ru": "AI / LLM",
            "en": "AI / LLM"
          },
          "items": {
            "ru": "RAG, LangChain, Ollama, vLLM, pgvector, эмбеддинги, tool calling, structured output, MCP, LLM-as-judge, промпт-инжиниринг, Claude Code, Python",
            "en": "RAG, LangChain, Ollama, vLLM, pgvector, embeddings, tool calling, structured output, MCP, LLM-as-judge, prompt engineering, Claude Code, Python"
          }
        },
        {
          "label": {
            "ru": "Data",
            "en": "Data"
          },
          "items": "PostgreSQL, Liquibase, ClickHouse, MongoDB, Elasticsearch, Redis, S3/MinIO"
        },
        {
          "label": {
            "ru": "Infrastructure",
            "en": "Infrastructure"
          },
          "items": "Git, Gradle, Kafka, Keycloak, Vault, Docker / Compose, Kubernetes, Nginx, GitLab CI, GitHub Actions, Prometheus, Grafana, Linux"
        },
        {
          "label": {
            "ru": "Testing",
            "en": "Testing"
          },
          "items": "JUnit 5, Mockito, Testcontainers, WireMock, k6"
        }
      ]
    },
    "insurtech": {
      "label": {
        "ru": "InsurTech",
        "en": "InsurTech"
      },
      "file": {
        "ru": "Дорохин_Игорь_Java_InsurTech",
        "en": "Dorokhin_Igor_Java_InsurTech"
      },
      "role": {
        "ru": "Middle Java Developer · FinTech / InsurTech · AI / LLM",
        "en": "Middle Java Developer · FinTech / InsurTech · AI / LLM"
      },
      "about": {
        "ru": [
          "Более 3 лет на Java / Spring Boot в финансовом секторе. Разрабатываю платформу актуарных расчётов и регуляторной отчётности для НПФ, страховых компаний и банков. Знаю предметную область: МСФО 17, треугольники развития убытков, отчётные периоды и согласование, требования регулятора к аудиту и доступу.",
          "Профессионально работаю с LLM: понимаю, когда LLM не нужна и хватит регулярки или детерминированного алгоритма, проектирую системы с LLM (RAG, tool calling, structured output, MCP, агенты с ретраями, фолбэками, гардрейлами и бюджетами), запускаю локальные модели (Ollama, vLLM, квантизация), оцениваю качество через LLM-as-judge и регрессионные тесты и защищаю от prompt injection. Каждый день работаю в Claude Code."
        ],
        "en": [
          "3+ years of Java / Spring Boot in the financial sector. I build a platform for actuarial calculations and regulatory reporting for pension funds, insurers and banks. I know the domain: IFRS 17, loss development triangles, reporting periods and approvals, regulatory requirements for audit and access.",
          "I work with LLMs professionally: I can tell when an LLM isn't needed and a regex or a deterministic algorithm will do, design systems with LLMs (RAG, tool calling, structured output, MCP, agents with retries, fallbacks, guardrails and budgets), run local models (Ollama, vLLM, quantization), evaluate quality with LLM-as-judge and regression tests, and defend against prompt injection. I use Claude Code every day."
        ]
      },
      "jobs": [
        {
          "company": {
            "ru": "RTL Consulting (бывш. SAS Enterprise)",
            "en": "RTL Consulting (formerly SAS Enterprise)"
          },
          "period": {
            "ru": "Сентябрь 2023 — настоящее время",
            "en": "September 2023 — present"
          },
          "title": {
            "ru": "Java Backend Developer",
            "en": "Java Backend Developer"
          },
          "summary": {
            "ru": "Платформа актуарных расчётов для НПФ, страховых компаний и банков (продукты ПДС, ОПС, НПО). Среди клиентов — СберНПФ, ВТБ, Газфонд ПН, Благосостояние и Ренессанс страхование. Стек: Java 17, Spring Boot 3, PostgreSQL, Kafka, Keycloak, ClickHouse, MongoDB, Kubernetes, Python.",
            "en": "Actuarial calculation platform for pension funds, insurers and banks (voluntary pension, mandatory pension and long-term savings products). Clients include SberNPF, VTB, Gazfond, Blagosostoyanie and Renaissance Insurance. Stack: Java 17, Spring Boot 3, PostgreSQL, Kafka, Keycloak, ClickHouse, MongoDB, Kubernetes, Python."
          },
          "groups": [
            {
              "title": {
                "ru": "Actuarial Calculations & Reporting",
                "en": "Actuarial Calculations & Reporting"
              },
              "items": {
                "ru": [
                  "Цепочки расчётов (МСФО 17, формирование портфелей) по графу зависимостей (DAG): независимые калькуляторы идут параллельно, зависимые — по готовности данных; отмена, итоговый статус, результаты в отчётных формах",
                  "Отчётные периоды с генерацией через очереди и защитой от повторного согласования; треугольники развития убытков в отдельном сервисе с алгоритмом классификации и RBAC; отчёт по доходности фондов относительно бенчмарка (JasperReports, Apache POI)"
                ],
                "en": [
                  "Calculation chains (IFRS 17, portfolio formation) driven by a dependency graph (DAG): independent calculators run in parallel, dependent ones once inputs are ready; cancellation, final status, results attached to reporting forms",
                  "Reporting periods with queue-based generation and protection against repeated approval; loss development triangles in a separate service with a classification algorithm and RBAC; fund performance report against a benchmark (JasperReports, Apache POI)"
                ]
              }
            },
            {
              "title": {
                "ru": "Audit, Security & Integrations",
                "en": "Audit, Security & Integrations"
              },
              "items": {
                "ru": [
                  "Спроектировал журнал аудита с нуля (Spring AOP, фильтры, потоковый экспорт CSV/XLSX) и вынес его в отдельный сервис с общей библиотекой на Kafka. При росте до миллионов записей перевёл его с PostgreSQL на ClickHouse, выборки ускорились в 3 раза",
                  "Интеграция с SIEM (сессии Keycloak, неуспешные входы, админ-события), секреты 5 сервисов в HashiCorp Vault, проверка по OWASP Top 10 и защита от SQL-инъекций в динамических запросах",
                  "Перевёл сервис интеграций на Quarkus, выгрузка во внешние БД через Kafka, документы с вложенным JSON перенёс в MongoDB. CI/CD в GitLab CI с деплоем в Kubernetes, мониторинг и алерты в Prometheus и Grafana"
                ],
                "en": [
                  "Designed the audit log from scratch (Spring AOP, filters, streaming CSV/XLSX export) and moved it into a dedicated service with a shared Kafka library. When it grew to millions of records, moved it from PostgreSQL to ClickHouse, making queries about 3x faster",
                  "SIEM integration (Keycloak sessions, failed logins, admin events), secrets of 5 services in HashiCorp Vault, OWASP Top 10 checks and SQL injection protection in dynamic queries",
                  "Migrated the integration service to Quarkus, export to external databases over Kafka, moved nested JSON documents to MongoDB. GitLab CI/CD with deployment to Kubernetes, Prometheus and Grafana monitoring and alerts"
                ]
              }
            },
            {
              "title": {
                "ru": "AI / LLM",
                "en": "AI / LLM"
              },
              "items": {
                "ru": [
                  "С нуля сделал RAG-ассистента по инструкциям платформы на локальной LLM, чтобы данные клиентов не уходили во внешние API: Python, FastAPI, LangChain, Ollama, pgvector. Ответы только по документам со ссылками на источники и отказ, если ответа нет",
                  "Встроил LLM в сервисы через tool calling и structured output: ретраи, таймауты, фолбэк без LLM, маскирование персональных данных перед отправкой в модель; качество проверяю регрессионным набором вопросов и LLM-as-judge"
                ],
                "en": [
                  "Built a RAG assistant from scratch for the platform manuals on a local LLM so client data never leaves for external APIs: Python, FastAPI, LangChain, Ollama, pgvector. Answers strictly from the documents with source links, and a refusal when there is no answer",
                  "Integrated LLMs into services via tool calling and structured output: retries, timeouts, a non-LLM fallback, masking personal data before it reaches the model; quality checked with a regression question set and LLM-as-judge"
                ]
              }
            }
          ]
        }
      ],
      "skills": [
        {
          "label": {
            "ru": "Backend",
            "en": "Backend"
          },
          "items": "Java 17+ (OOP, design patterns), Spring Boot 3, Spring Data JPA, Spring Security (OAuth2/OIDC), Spring AOP, Spring Cloud, Quarkus, Kotlin, Go"
        },
        {
          "label": {
            "ru": "AI / LLM",
            "en": "AI / LLM"
          },
          "items": {
            "ru": "RAG, LangChain, Ollama, vLLM, pgvector, эмбеддинги, tool calling, structured output, MCP, LLM-as-judge, промпт-инжиниринг, Claude Code, Python",
            "en": "RAG, LangChain, Ollama, vLLM, pgvector, embeddings, tool calling, structured output, MCP, LLM-as-judge, prompt engineering, Claude Code, Python"
          }
        },
        {
          "label": {
            "ru": "Data",
            "en": "Data"
          },
          "items": "PostgreSQL, SQL, Liquibase, ClickHouse, MongoDB, Elasticsearch, Redis, JasperReports, Apache POI"
        },
        {
          "label": {
            "ru": "Infrastructure",
            "en": "Infrastructure"
          },
          "items": "Git, Gradle, Kafka, Keycloak, HashiCorp Vault, SIEM, Docker, Kubernetes, GitLab CI, Prometheus, Grafana"
        },
        {
          "label": {
            "ru": "Testing",
            "en": "Testing"
          },
          "items": "JUnit 5, Mockito, Testcontainers, WireMock, k6"
        },
        {
          "label": {
            "ru": "Domain",
            "en": "Domain"
          },
          "items": {
            "ru": "МСФО 17, НПФ (ПДС / ОПС / НПО), треугольники развития убытков, отчётные периоды, аудит",
            "en": "IFRS 17, pension funds, loss development triangles, reporting periods, audit"
          }
        }
      ]
    }
  }
};

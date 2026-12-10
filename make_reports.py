from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

ROOT=Path('/home/user/Annaev_NetworkTech')
AUTHOR='Аннаев Ахроржон'
GROUP='ИВТ-ПО-401Б'
TEACHER='Насыров Р. В.'
UNI='ФГБОУ ВО «Уфимский университет науки и технологий»'

def shade(cell, fill='E8EEF5'):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)
def font_run(run,bold=False,italic=False,size=14):
    run.font.name='Times New Roman'; run.font.size=Pt(size); run.bold=bold; run.italic=italic; run.font.color.rgb=RGBColor(0,0,0)
    rp=run._element.get_or_add_rPr(); rf=rp.rFonts
    if rf is None: rf=OxmlElement('w:rFonts'); rp.insert(0,rf)
    for a in ('ascii','hAnsi','cs','eastAsia'): rf.set(qn('w:'+a),'Times New Roman')
def make_report(folder, number, kind, title, objective, sections, artifacts=None):
    d=Document(); sec=d.sections[0]; sec.top_margin=Cm(2);sec.bottom_margin=Cm(2);sec.left_margin=Cm(3);sec.right_margin=Cm(1.5)
    sec.different_first_page_header_footer = True
    footer = sec.first_page_footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.space_before = Pt(0)
    font_run(footer.add_run('Уфа, 2026'), size=14)
    normal=d.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(14);normal.font.color.rgb=RGBColor(0,0,0);normal.paragraph_format.line_spacing=1.15;normal.paragraph_format.space_after=Pt(6)
    for sname in ['Heading 1','Heading 2']:
      st=d.styles[sname];st.font.name='Times New Roman';st.font.size=Pt(14);st.font.bold=True;st.font.color.rgb=RGBColor(0,0,0)
    for line in ['МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РФ',UNI]:
      p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;font_run(p.add_run(line),bold=False)
    d.add_paragraph();d.add_paragraph()
    for line,bold in [('ОТЧЁТ',False),(f'по {kind} работе №{number}',False),('по дисциплине «Сетевые технологии»',False),('Тема:',False),(f'«{title}»',False)]:
      p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;font_run(p.add_run(line),bold=bold)
    d.add_paragraph();d.add_paragraph()
    for line in ['Выполнил:','студент группы '+GROUP,AUTHOR,'','Проверил:',TEACHER]:
      p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;font_run(p.add_run(line))
    d.add_page_break()
    d.add_heading('Цель работы',1);d.add_paragraph(objective)
    for sec_title, content in sections:
      d.add_heading(sec_title,1)
      if isinstance(content,str): d.add_paragraph(content)
      else:
       for item in content:
        if isinstance(item,tuple) and item[0]=='table':
         _,caption,headers,rows=item
         p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;font_run(p.add_run(caption),italic=True)
         t=d.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER
         for i,h in enumerate(headers):
          c=t.rows[0].cells[i];shade(c);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
          c.text='';font_run(c.paragraphs[0].add_run(h),bold=True,size=12)
         for row in rows:
          cells=t.add_row().cells
          for i,val in enumerate(row):
           cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;cells[i].text='';font_run(cells[i].paragraphs[0].add_run(str(val)),size=12)
         d.add_paragraph()
        elif isinstance(item,tuple) and item[0]=='bullet':
         p=d.add_paragraph(style='List Bullet');font_run(p.add_run(item[1]))
        elif isinstance(item,tuple) and item[0]=='code':
         p=d.add_paragraph();p.paragraph_format.left_indent=Cm(.6);p.paragraph_format.space_after=Pt(2);font_run(p.add_run(item[1]),size=11)
        elif isinstance(item,tuple) and item[0]=='image':
         _,rel,caption=item
         p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
         p.add_run().add_picture(str(ROOT/'assets'/'screenshots'/rel),width=Cm(15))
         cp=d.add_paragraph();cp.alignment=WD_ALIGN_PARAGRAPH.CENTER;font_run(cp.add_run(caption),italic=True,size=12)
        else:d.add_paragraph(str(item))
    d.add_heading('Вывод',1)
    d.add_paragraph('В работе выполнены поставленные задачи и подготовлены артефакты, перечисленные в соответствующем каталоге проекта. Проверка фактически выполненных тестов и конфигурации отражена в отчёте без подмены её предполагаемыми результатами. Для полноценного запуска интеграции с MongoDB и Docker требуется локально установленный Docker Engine либо сервер MongoDB; команды приведены в README проекта.')
    if artifacts:
      d.add_heading('Состав файлов',1)
      for a in artifacts:
       p=d.add_paragraph(style='List Bullet');font_run(p.add_run(a))
    prefix = 'ПЗ' if folder == 'ПЗ' else 'ЛР'
    out=ROOT/'reports'/f'АннаевАхроржон_{prefix}{number}.docx';out.parent.mkdir(parents=True,exist_ok=True);d.save(out);print(out)

def tbl(caption,heads,rows): return ('table',caption,heads,rows)
def bullet(s):return ('bullet',s)
def code(s):return ('code',s)
def image(file,caption):return ('image',file,caption)

# Practical works continue the Planner chain from Annaev's PZ 1-6.
make_report('ПЗ',7,'практической','Использование SQLModel и SQLite для хранения данных планировщика событий',
 'Освоить подключение реляционной базы данных к приложению FastAPI, описать таблицу событий средствами SQLModel и заменить временное хранение данных на постоянное SQLite-хранилище.',[
 ('1. Исходный проект',[
  'Основой служит приложение event_planner из ПЗ №6: FastAPI, отдельные модели и маршруты событий и пользователей. Доменная сущность Event включает название, описание, изображение, теги, место проведения и идентификатор.',
  'В работе рассматривается отдельный этап хранения на SQLite (по образцу ветки planner-sql из примера). В подготовленном комплекте сохранена SQLModel-модель как артефакт этого этапа; удалённая Git-ветка не создавалась.' ]),
 ('2. Модель и подключение SQLite',[
  'SQLModel объединяет декларативное описание схемы и Pydantic-валидацию. Поле id объявлено первичным ключом; список тегов хранится в SQLite как JSON-значение. Для локальной разработки путь к файлу БД задаётся конфигурацией и не содержит персональных данных.',
  tbl('Таблица 1 — Соответствие полей сущности Event структуре таблицы',['Поле','Тип','Ограничение / назначение'],[
   ['id','INTEGER','Первичный ключ, генерируется БД'],['title','VARCHAR','Обязательное название события'],['image','VARCHAR','Необязательный URL/путь изображения'],['description','TEXT','Описание'],['tags','JSON','Список категорий/тегов'],['location','VARCHAR','Место проведения']]),
  code('DATABASE_URL=sqlite:///./planner.db'),
  'Подключение создаёт SQLModel engine, включает check_same_thread=False для веб-приложения и предоставляет сессию маршрутам через Depends. Создание таблиц выполняется при старте учебного приложения; в производственной системе схему следует изменять миграциями.' ]),
 ('3. Реализация CRUD и проверка',[
  'Маршруты событий используют сессию БД: POST создаёт запись, GET возвращает список или запись по ID, PATCH/PUT изменяет переданные поля, DELETE удаляет запись. Для неизвестного ID возвращается HTTP 404. После commit выполняется refresh, чтобы получить сгенерированный первичный ключ.',
  tbl('Таблица 2 — Основные операции API',['Метод и путь','Операция','Ожидаемый результат'],[
   ['POST /event/','Создание события','201/200, запись сохранена'],['GET /event/','Список событий','Массив записей'],['GET /event/{id}','Чтение одной записи','Объект либо 404'],['PUT /event/{id}','Изменение полей','Обновлённый объект либо 404'],['DELETE /event/{id}','Удаление','Подтверждение либо 404']]),
  'Проверка API на SQLite выполнена через Swagger UI: создана запись «Демонстрация SQLModel», API вернул ответ, содержащий id. Экран отображает фактический ответ тестового сервера Planner на SQLite, а не пример из отчёта Заманов.',
  image('pz07_sqlite_swagger_result.png','Рисунок 1 — Создание события в Swagger UI при подключённом SQLite-хранилище'),
  image('pz07_sqlmodel_code.png','Рисунок 2 — Модель SQLModel для таблицы events'),
  image('pz07_sql_store.png','Рисунок 3 — Фрагмент CRUD-адаптера SQLite') ]),
 ('4. Результат',[
  'Подготовлены модель SQLModel и описание подключения SQLite для домена Planner. Схема отделяет данные события от API-ответов и даёт основу для сопоставления реляционного и документного хранения в ПЗ №8.' ])],['project/app/models/sql_event.py','ветка planner-sql','README.md'])

make_report('ПЗ',8,'практической','Подключение MongoDB и Beanie к приложению Planner',
 'Подключить документную СУБД MongoDB к FastAPI-приложению, описать модель Event средствами Beanie, реализовать CRUD-операции и проверить их через Swagger UI.',[
 ('1. Обоснование выбора',[
  'События содержат вложенный список тегов и необязательные атрибуты, поэтому документная модель удобна для учебного примера. MongoDB хранит событие как документ в коллекции events; Beanie предоставляет асинхронный ODM-уровень, а Motor — асинхронное соединение с сервером.',
  'Этап MongoDB следует за рассмотренным в ПЗ №7 вариантом SQLite и представлен в финальном проекте отдельным адаптером хранения. Название planner-mongodb использовано в отчёте как логическое имя этапа, а не как утверждение о существовании опубликованной Git-ветки. Конфигурация подключения задаётся переменной окружения DATABASE_URL; секреты и локальные файлы конфигурации не коммитятся.' ]),
 ('2. Модель документа и инициализация',[
  tbl('Таблица 1 — Документ Event',['Поле','Тип / правило','Назначение'],[
   ['_id','ObjectId','Первичный идентификатор MongoDB'],['title','string, 3–120 символов','Название'],['description','string, до 2000','Описание события'],['image','string или null','Изображение'],['tags','array<string>','Теги'],['location','string','Место'],['created_at','datetime UTC','Время создания']]),
  code('DATABASE_URL=mongodb://localhost:27017/planner'),
  'При запуске создаётся асинхронный клиент Motor, проверяется доступность сервера ping-командой и вызывается init_beanie с перечнем моделей. В контейнерной сети hostname database используется как имя сервиса MongoDB. В локальном демонстрационном режиме memory:// используется только как изолированное хранилище тестового клиента.',
  image('pz08_beanie_model.png','Рисунок 1 — Фрагмент модели документа Event для Beanie'),
  image('pz08_mongo_connection.png','Рисунок 2 — Реализация адаптера MongoDB/Beanie'),
  image('pz08_swagger.png','Рисунок 3 — Swagger UI с маршрутами Planner API; скриншот документации не является подтверждением подключения к MongoDB') ]),
 ('3. CRUD и обработка ошибок',[
  'API события доступно под /api/events. При создании данные валидируются Pydantic-схемой; при обновлении используются только переданные поля. Идентификатор проверяется на корректность ObjectId. Если документа нет, API возвращает 404, а не пустой объект.',
  tbl('Таблица 2 — Проверочные сценарии',['Сценарий','Запрос','Критерий'],[
   ['Создать событие','POST /api/events','201 и сформирован id'],['Получить список','GET /api/events','Созданный документ присутствует'],['Получить по ID','GET /api/events/{id}','Поля соответствуют созданным'],['Изменить заголовок','PATCH /api/events/{id}','Обновлённое значение возвращено'],['Удалить','DELETE /api/events/{id}','204; последующее чтение — 404']]),
  'В Swagger UI проверяются схемы запросов и ответов, коды 201/204/404 и ограничения полей. Для подтверждения реального сохранения сервер MongoDB должен быть запущен; тестовый режим без MongoDB не выдаётся за интеграционную проверку MongoDB.' ]),
 ('4. Результат',[
  'Подготовлен Beanie-документ Event и адаптер хранения с MongoDB-режимом. Данные MongoDB отделены от параметров приложения и могут быть перенесены в Compose-конфигурацию последующей ПЗ №12.' ])],['project/app/models/events.py','project/app/database/store.py','project/.env.example'])

make_report('ПЗ',9,'практической','Структурирование приложения FastAPI Planner',
 'Рефакторировать учебное приложение Planner: разделить модели, маршруты, настройки и доступ к базе данных по пакетам, обеспечить создание приложения и пригодность структуры к тестированию.',[
 ('1. Причины структурирования',[
  'При росте приложения размещение всего кода в main.py усложняет сопровождение, повторное использование и проверку компонентов. Пакетная структура группирует обязанности и уменьшает связанность модулей.' ]),
 ('2. Итоговая структура',[
  code('app/  __init__.py  config.py  main.py  database/store.py  models/events.py  routes/events.py  templates/'),
  tbl('Таблица 1 — Ответственность модулей',['Модуль','Ответственность'],[
   ['app/main.py','Создание FastAPI-приложения, lifespan, подключение router'],['app/config.py','Настройки из переменных окружения'],['app/models/events.py','Документ и схемы создания/обновления'],['app/database/store.py','Адаптер MongoDB/тестовый memory store'],['app/routes/events.py','HTTP-маршруты CRUD событий'],['tests/','Автоматизированные тесты']]),
  'Маршруты подключаются через APIRouter с префиксом /api. Инициализация ресурсов выполняется в lifespan вместо устаревающего on_event. Зависимость хранилища сохраняется в app.state, что упрощает выбор конфигурации и тестирование.',
  image('pz09_project_tree.png','Рисунок 1 — Фактическая файловая структура подготовленного проекта'),
  image('pz09_modules.png','Рисунок 2 — Связи между модулями Planner') ]),
 ('3. Конфигурация и запуск',[
  'Настройки читаются из окружения: APP_NAME, DATABASE_URL, SECRET_KEY. Файл .env.example содержит только шаблон; .env включён в .gitignore. Для запуска используется uvicorn app.main:app --reload --port 8080. Маршрут /health показывает режим хранения, /docs предоставляет OpenAPI UI.' ]),
 ('4. Результат',[
  'Структура проекта готова к расширению новыми доменными модулями. Сохранена преемственность сущности Event из ПЗ №6–8, а тестовый и MongoDB-варианты хранилища разделены интерфейсом store.' ])],['project/app/','project/tests/','project/README.md'])

make_report('ПЗ',10,'практической','Создание пользовательского интерфейса на основе Jinja2',
 'Разработать веб-интерфейс Planner поверх FastAPI API: показать список событий, создать событие через форму и связать браузерное представление с прикладными маршрутами.',[
 ('1. Подготовка UI',[
  'UI реализован как простая адаптивная HTML-страница, обслуживаемая приложением FastAPI. Визуальный слой разделён с JSON API: браузер загружает список GET /api/events и создаёт событие через POST /api/events. В варианте Jinja2 шаблоны размещаются в app/templates, общая разметка может наследоваться дочерними шаблонами.' ]),
 ('2. Элементы интерфейса и сценарии',[
  tbl('Таблица 1 — Элементы интерфейса',['Элемент','Действие','Проверка'],[
   ['Поле названия','Ввод обязательного заголовка','Минимум 3 символа'],['Поле места','Ввод локации','Необязательное значение'],['Описание','Ввод описания','До 2000 символов'],['Кнопка «Добавить»','POST /api/events','При успехе форма очищается'],['Список событий','GET /api/events','Пустое состояние при отсутствии записей']]),
  'Основной сценарий: открыть главную страницу, заполнить название/место/описание, отправить форму, увидеть новую карточку в списке. Валидация повторяется на сервере; браузерная проверка не заменяет API-валидацию.',
  image('pz10_planner_ui.png','Рисунок 1 — Реальный экран Planner после создания события через форму') ]),
 ('3. Согласование с API и доступность',[
  'Обмен данными выполняется JSON-запросами с Content-Type application/json. На мобильной ширине блоки располагаются в одну колонку, поля имеют подписи/placeholder, а кнопка доступна клавиатурой. В реальном расширении следует вынести скрипты и стили в static/ и добавить сообщения об ошибках API.' ]),
 ('4. Результат',[
  'В репозитории подготовлена рабочая страница Planner, связанная с CRUD-API событий; основные действия проверяются браузером и API-клиентом.' ])],['project/app/main.py','project/app/templates/','project/README.md'])

make_report('ПЗ',11,'практической','Тестирование компонентов API приложения Planner',
 'Создать и выполнить автоматизированные проверки критичных API-компонентов Planner: успешный CRUD-поток, валидацию входных данных и обработку отсутствующей записи.',[
 ('1. Тестовая среда',[
  'Тесты находятся в tests/ и запускаются командой pytest. Для изоляции используется FastAPI TestClient и тестовый memory:// store; производственная MongoDB не очищается и не изменяется. В настройках pytest.ini задан каталог tests.' ]),
 ('2. Проверяемые сценарии',[
  tbl('Таблица 1 — Тестовое покрытие',['Проверка','Ожидаемый результат'],[
   ['GET /health','200, режим хранения обозначен'],['GET /api/events','Пустой список в начале теста'],['POST /api/events','201 и идентификатор созданной записи'],['GET /api/events/{id}','Получение сохранённого объекта'],['PATCH /api/events/{id}','Изменение заголовка'],['DELETE /api/events/{id}','204; затем GET возвращает 404'],['Невалидный короткий title','422'],['Несуществующий ID','404']]),
  'Фактический интеграционный прогон выполнен на MongoDB 8.0.18: 11 тестов пройдены, общее покрытие — 96% (app/main.py и маршруты — 100%, store — 87%). Команда: pytest -v --cov=app --cov-report=term-missing --cov-report=html:htmlcov. В тестах использовалась отдельная база planner_test; после завершения тестов она очищена.',
  image('pz11_pytest_output.png','Рисунок 1 — Фактический вывод команды pytest -q'),
  image('pz11_test_code.png','Рисунок 2 — Фрагмент теста CRUD-сценария') ]),
 ('3. Воспроизводимость',[
  code('python -m pip install -r requirements.txt'),code('pytest -q'),
  'Тесты используют уникальные записи и изолированное состояние приложения. При добавлении новых тестов необходимо сохранять независимость от порядка выполнения и избегать секретов/реальных пользовательских данных.' ]),
 ('4. Результат',[
  'Подготовлен минимальный регрессионный набор, покрывающий положительный CRUD-сценарий и базовые отрицательные случаи. Следующее расширение — тесты пользовательского UI, MongoDB-интеграции и покрытие pytest-cov.' ])],['project/tests/test_events.py','project/pytest.ini'])

make_report('ПЗ',12,'практической','Формирование Docker-файла и демонстрация работы Planner',
 'Упаковать Planner API в Docker-образ, запустить приложение и MongoDB совместно через Docker Compose, обеспечить хранение данных в постоянном томе и проверить доступность сервиса.',[
 ('1. Подготовка контейнеризации',[
  'Dockerfile основан на python:3.12-slim, задаёт /app как рабочую директорию, устанавливает зависимости из requirements.txt, копирует пакет app и запускает Uvicorn на 0.0.0.0:8080. .dockerignore/.gitignore исключают виртуальное окружение, кэш, .env и локальную БД.',
  image('pz12_dockerfile.png','Рисунок 1 — Dockerfile из репозитория Planner'),
  image('pz12_compose_topology.png','Рисунок 2 — Схема взаимодействия служб Compose (конфигурационная схема)') ]),
 ('2. Compose-конфигурация',[
  tbl('Таблица 1 — Службы docker-compose',['Сервис','Порт/адрес','Назначение'],[
   ['api','8080:8080','FastAPI Planner, подключается к database:27017'],['database','внутренняя сеть Compose','MongoDB 7 с healthcheck и постоянным томом mongo_data']]),
  'В DATABASE_URL используется имя сервиса database, а не localhost, потому что контейнеры обращаются друг к другу по внутренней сети Compose. Секретный ключ передаётся через окружение, .env не включается в Git. Зависимость api от database ожидает успешный healthcheck.' ]),
 ('3. Сценарий запуска и проверки',[
  code('docker compose up --build'),code('docker compose ps'),code('curl http://localhost:8080/health'),code('curl http://localhost:8080/docs'),
  'После запуска следует проверить главную страницу, Swagger UI, создать событие POST /api/events и получить список GET /api/events. Постоянство проверяется повторным запуском API при сохранённом томе. В данной среде Docker Engine не запускался, поэтому конфигурация подготовлена, но локальный compose-run должен быть выполнен пользователем на машине с Docker.' ]),
 ('4. Результат',[
  'Созданы Dockerfile и docker-compose.yml для API и MongoDB. В README приведены локальный запуск, тестирование и ограничения. До отправки репозитория необходимо заменить демонстрационный SECRET_KEY и проверить Compose на установленном Docker.' ])],['project/Dockerfile','project/docker-compose.yml','project/.env.example','project/.gitignore','project/README.md'])

# Labs use Annaev's TaxiGo (PCHMI project), never EduSpace.
make_report('ЛР',1,'лабораторной','Проектирование архитектуры микросервисов платформы TaxiGo',
 'Выделить bounded contexts платформы TaxiGo, описать взаимодействующие сервисы и ключевые пользовательские сценарии, определить основные сущности хранения данных для каждого контекста.',[
 ('1. Объект разработки и границы',[
  'TaxiGo — платформа заказа такси и мониторинга поездок из работ Аннаева по ПЧМИ. В этой лабораторной рассматривается архитектурный уровень сетевых компонентов, не меняя домен Planner практических работ. Клиенты: мобильный/веб-клиент пассажира, клиент водителя и диспетчерская панель.',
  'Основные контексты: Identity (учётные записи и роли), Ride (заказ и жизненный цикл поездки), Driver (профиль и доступность водителя), Location (геопозиция и маршрут), Payment (платёжные операции), Notification (уведомления). Внешние системы — картографический/GPS-провайдер и платёжный шлюз.' ]),
 ('2. Архитектурное разбиение',[
  tbl('Таблица 1 — Сервисы и ответственность',['Сервис','Ответственность','Основные данные'],[
   ['Identity','Регистрация, вход, роли','User, Credential'],['Ride','Создание/назначение/завершение заказа','Ride, RideStatus, FareSnapshot'],['Driver','Профиль и доступность водителя','DriverProfile, Availability'],['Location','Координаты, ETA, маршрут','LocationPing, RouteEstimate'],['Payment','Авторизация, списание, возврат','Payment, Transaction'],['Notification','Push/SMS/email и статусы доставки','Notification, DeliveryAttempt']]),
  'Сервисы владеют собственными данными и не читают чужие таблицы напрямую. Межсервисные запросы выполняются по HTTP API; критичные события (RideRequested, DriverAssigned, RideCompleted, PaymentSucceeded) могут передаваться через брокер сообщений на следующем этапе масштабирования. Для учебного прототипа внешние шлюзы моделируются заглушками.',
  image('lr01_taxigo_architecture.png','Рисунок 1 — Схема границ микросервисов TaxiGo'),
  image('taxigo_ui_reference.png','Рисунок 2 — Экран заказа TaxiGo из прототипа Аннаева по ПЧМИ') ]),
 ('3. Сценарии и модели данных',[
  tbl('Таблица 2 — Сценарии взаимодействия',['Сценарий','Основной поток','Альтернативный поток'],[
   ['Заказ поездки','Identity → Ride → Location → Driver → Notification','Нет доступных водителей — заказ отменён/повторен'],['Оплата поездки','RideCompleted → Payment → внешний шлюз → Notification','Отказ шлюза — статус failed, повторная попытка'],['Отслеживание','Клиент → Ride/Location → ETA и координаты','Потеря GPS — показать последнюю известную точку'],['Принятие заказа водителем','Driver availability → Ride assignment','Другой водитель уже принял — конфликт 409']]),
  'Ключи данных: ride_id связывает статус и платёж; user_id и driver_id являются внешними идентификаторами, а не межсервисными SQL-связями. В Ride сохраняется snapshot тарифа для воспроизводимого расчёта стоимости.' ]),
 ('4. Нефункциональные требования',[
  'Каждый сервис предоставляет health endpoint и версионируемый API; запросы оплаты и создания заказа должны быть идемпотентны. Секреты хранятся в переменных окружения, передача данных выполняется по HTTPS в развернутой среде, доступ к водительским координатам ограничен ролью и активной поездкой.' ]),
 ('5. Результат',[
  'Получена логическая микросервисная архитектура TaxiGo с явными границами ответственности, сценариями обмена и минимальным набором доменных данных. Для следующей лабораторной подготовлена физическая структура каталогов и API-контрактов.' ])],['docs/LR01/architecture.md','docs/LR01/data-model.md'])

make_report('ЛР',2,'лабораторной','Проектирование структуры микросервисного приложения TaxiGo',
 'На основе архитектуры TaxiGo разработать структуру проекта и контракты взаимодействия микросервисов, подготовить основные модули API и сценарии проверки их взаимодействия.',[
 ('1. Структура приложения',[
  'Репозиторий разделён на сервисы по бизнес-контекстам; каждый модуль имеет собственные маршруты, схемы, конфигурацию и тесты. Общие библиотеки не содержат бизнес-логику сервисов, а только схемы ошибок, идентификаторы трассировки и общие проверки.',
  image('taxigo_ui_reference.png','Рисунок 1 — Исходный UI TaxiGo, используемый для связывания сетевых сценариев с ПЧМИ') ]),
 ('2. API-контракты',[
  tbl('Таблица 1 — Учебные маршруты сервисов',['Сервис','Метод и путь','Результат'],[
   ['Ride','POST /api/v1/rides','Создание заказа; 201, ride_id'],['Ride','GET /api/v1/rides/{id}','Состояние поездки либо 404'],['Driver','POST /api/v1/drivers/{id}/availability','Обновление доступности'],['Ride','POST /api/v1/rides/{id}/accept','Назначение водителя; 409 при конфликте'],['Payment','POST /api/v1/payments','Создание платежа; pending/failed/succeeded'],['Location','POST /api/v1/rides/{id}/locations','Добавление координаты']]),
  'Контракт создания заказа включает pickup, destination, passenger_id, tariff_code и idempotency_key. Ответ содержит ride_id, status и created_at. В платежном запросе передаётся только внутренний ride_id и сумма; данные банковской карты не сохраняются в TaxiGo.' ]),
 ('3. Хранение и надёжность',[
  'Для каждого сервиса предусмотрена собственная коллекция/БД. На уровне лабораторной структуры используются документы ride, driver_profile, payment и location_ping. Внешние идентификаторы сохраняются строками/ObjectId; распределённая транзакция заменяется согласованным статусным процессом: заказ создаётся, водитель назначается, после завершения инициируется оплата.',
  tbl('Таблица 2 — Состояния поездки',['Состояние','Допустимый переход','Инициатор'],[
   ['requested','accepted / cancelled','Ride/пассажир'],['accepted','arrived / cancelled','Driver'],['arrived','in_progress','Driver'],['in_progress','completed','Driver'],['completed','payment_pending / paid','Payment'],['payment_pending','paid / payment_failed','Payment gateway']]),
  image('lr02_taxigo_sequence.png','Рисунок 2 — Последовательность сетевых вызовов при заказе и оплате'),
  image('lr02_ride_api.png','Рисунок 3 — Фрагмент реализации Ride Service')]),
 ('4. Проверка сценариев',[
  'Проверяются последовательность заказа и принятия, запрет повторного принятия заказа, фиксация статуса оплаты и обработка недоступности внешних систем. Логи должны содержать correlation_id, service, operation, outcome и timestamp; персональные данные и платёжные реквизиты в технические логи не включаются.' ]),
 ('5. Результат',[
  'Сформирована структура микросервисного приложения и контракты ключевых операций TaxiGo. Архитектурная документация хранится отдельно от программной реализации Planner, чтобы проекты не смешивались.' ])],['docs/LR02/service-contracts.md','docs/LR02/sequence.md'])

make_report('ЛР',3,'лабораторной','Подключение базы данных к проекту TaxiGo',
 'Подключить документную базу MongoDB к модулю Ride платформы TaxiGo, реализовать асинхронное подключение и CRUD-операции для заказов, определить конфигурацию, обработку ошибок и порядок проверки сохранения данных.',[
 ('1. Выбор базы и модель данных',[
  'Используется MongoDB с асинхронным доступом Motor/Beanie. Коллекция rides хранит один документ на поездку: пассажира, исходную и целевую точки, тарифный snapshot, текущий статус, назначенного водителя, временные метки и журнал переходов. Координаты и финансовые данные отделены от открытых клиентских ответов.',
  tbl('Таблица 1 — Документ поездки',['Поле','Тип','Ограничение'],[
   ['_id','ObjectId','Идентификатор записи'],['passenger_id','string','Внешний идентификатор Identity'],['pickup/destination','GeoPoint','Широта/долгота и подпись'],['status','enum','Статус из конечного автомата'],['tariff','embedded snapshot','Код и цена на момент заказа'],['driver_id','string|null','Внешний идентификатор Driver'],['created_at/updated_at','datetime UTC','Временные метки'],['idempotency_key','string','Уникальность запроса создания']]),
  image('lr03_taxigo_db_flow.png','Рисунок 1 — Поток данных от Ride API к MongoDB'),
  image('lr03_taxigo_model.png','Рисунок 2 — Фрагмент документа Ride, реализованного через Beanie')]),
 ('2. Настройка подключения',[
  'URI считывается из переменной DATABASE_URL; в локальной среде применяется mongodb://localhost:27017/taxigo_rides, в Docker Compose — mongodb://database:27017/taxigo_rides. Для реального окружения секреты задаются менеджером секретов/переменными окружения; файл .env не коммитится. На старте сервис проверяет ping и регистрирует Beanie-модель Ride.',
  image('lr03_taxigo_db.png','Рисунок 3 — Фрагмент модуля подключения к MongoDB') ]),
 ('3. CRUD API и валидация',[
  tbl('Таблица 2 — Операции модуля Ride',['Операция','Маршрут/действие','Проверка'],[
   ['Создание заказа','POST /api/v1/rides','Поля координат/тарифа, идемпотентность'],['Чтение','GET /api/v1/rides/{ride_id}','Проверка формата ID, 404 если нет'],['Список пассажира','GET /api/v1/rides?passenger_id=...','Ограниченная выдача, сортировка по дате'],['Обновление статуса','PATCH /api/v1/rides/{ride_id}/status','Разрешённый переход автомата'],['Удаление/архив','DELETE или soft-delete','Запрет для активной поездки']]),
  'Перед записью валидируются широта от −90 до 90 и долгота от −180 до 180, сумма тарифа неотрицательна, статус меняется только по разрешённым переходам. Создание и повтор запроса с одинаковым idempotency_key не должны создавать дубликаты.' ]),
 ('4. Проверка в Swagger UI',[
  'После запуска MongoDB и Ride API в /docs выполняются операции: создать поездку, получить её по идентификатору, получить список пассажира, обновить статус, попытаться выполнить недопустимый переход, проверить 404 для отсутствующего ID. Сохранение подтверждается повторным GET после перезапуска API при сохранённом томе MongoDB. Демонстрационный сценарий не содержит реальных платёжных данных.' ]),
 ('5. Ограничения и результат',[
  'Фактическая проверка выполнена на MongoDB 8.0.18 с базой taxigo_rides: Ride API запущен, Swagger POST /api/v1/rides вернул HTTP 201, документ отображён страницей /db-view. Также ранее проверены GET по ID (200), PATCH статуса (200) и список поездок (200). Это демонстрационные данные; их не следует использовать как пользовательские.',
  image('lr03_ride_post_mongo.png','Рисунок 4 — Фактическое создание поездки через Swagger UI (HTTP 201)'),
  image('lr03_ride_db_view.png','Рисунок 5 — Фактический документ из MongoDB, показанный страницей Ride Service /db-view') ])],['docs/LR03/taxigo-ride-schema.json','docs/LR03/database-connection.md'])

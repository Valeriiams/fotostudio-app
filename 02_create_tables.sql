CREATE TABLE dolzhnost (
    id_dolzhnosti INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    naimenovanie VARCHAR(100) NOT NULL UNIQUE,
    opisanie_obyazannostey TEXT
);

CREATE TABLE sotrudnik (
    id_sotrudnika INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    familiya VARCHAR(50) NOT NULL,
    imya VARCHAR(50) NOT NULL,
    otchestvo VARCHAR(50),
    data_rozhdeniya DATE NOT NULL,
    telefon VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    data_priema DATE NOT NULL,
    id_dolzhnosti INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('работает', 'уволен')),
    CONSTRAINT fk_sotrudnik_dolzhnost
        FOREIGN KEY (id_dolzhnosti)
        REFERENCES dolzhnost(id_dolzhnosti)
        ON DELETE RESTRICT,
    CHECK (data_rozhdeniya <= CURRENT_DATE),
    CHECK (data_priema >= data_rozhdeniya)
);

CREATE TABLE zakazchik (
    id_zakazchika INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    familiya VARCHAR(50) NOT NULL,
    imya VARCHAR(50) NOT NULL,
    telefon VARCHAR(20) UNIQUE,
    email VARCHAR(100) UNIQUE,
    CHECK (telefon IS NOT NULL OR email IS NOT NULL)
);

CREATE TABLE zal (
    id_zala INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nazvanie VARCHAR(100) NOT NULL UNIQUE,
    opisanie TEXT,
    vmestimost INTEGER NOT NULL CHECK (vmestimost > 0),
    cena_za_chas NUMERIC(10,2) NOT NULL CHECK (cena_za_chas >= 0),
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('доступен', 'на обслуживании', 'закрыт'))
);

CREATE TABLE oborudovanie (
    id_oborudovaniya INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nazvanie VARCHAR(100) NOT NULL,
    tip VARCHAR(50) NOT NULL,
    obshchee_kolichestvo INTEGER NOT NULL
        CHECK (obshchee_kolichestvo >= 0),
    cena_arendy_za_chas NUMERIC(10,2) NOT NULL
        CHECK (cena_arendy_za_chas >= 0),
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('доступно', 'на ремонте', 'списано'))
);

CREATE TABLE fotograf (
    id_fotografa INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_zakazchika INTEGER NOT NULL UNIQUE,
    specializaciya VARCHAR(100),
    ssylka_na_portfolio VARCHAR(255),
    stoimost_raboty_za_chas NUMERIC(10,2)
        CHECK (stoimost_raboty_za_chas >= 0),
    status_sotrudnichestva VARCHAR(20) NOT NULL
        CHECK (status_sotrudnichestva IN ('активен', 'приостановлен', 'завершён')),
    CONSTRAINT fk_fotograf_zakazchik
        FOREIGN KEY (id_zakazchika)
        REFERENCES zakazchik(id_zakazchika)
        ON DELETE RESTRICT
);

CREATE TABLE grafik_fotografa (
    id_perioda INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_fotografa INTEGER NOT NULL,
    data DATE NOT NULL,
    vremya_nachala TIME NOT NULL,
    vremya_okonchaniya TIME NOT NULL,
    status_dostupnosti VARCHAR(20) NOT NULL
        CHECK (status_dostupnosti IN ('доступен', 'недоступен')),
    CONSTRAINT fk_grafik_fotograf
        FOREIGN KEY (id_fotografa)
        REFERENCES fotograf(id_fotografa)
        ON DELETE RESTRICT,
    CHECK (vremya_okonchaniya > vremya_nachala)
);

CREATE TABLE bronirovanie (
    id_bronirovaniya INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_zakazchika INTEGER NOT NULL,
    id_zala INTEGER NOT NULL,
    id_fotografa INTEGER,
    data DATE NOT NULL,
    vremya_nachala TIME NOT NULL,
    vremya_okonchaniya TIME NOT NULL,
    cena_zala_za_chas NUMERIC(10,2) NOT NULL
        CHECK (cena_zala_za_chas >= 0),
    status VARCHAR(30) NOT NULL
        CHECK (status IN ('ожидает', 'подтверждено', 'отменено', 'завершено')),
    CONSTRAINT fk_bron_zakazchik
        FOREIGN KEY (id_zakazchika)
        REFERENCES zakazchik(id_zakazchika)
        ON DELETE RESTRICT,
    CONSTRAINT fk_bron_zal
        FOREIGN KEY (id_zala)
        REFERENCES zal(id_zala)
        ON DELETE RESTRICT,
    CONSTRAINT fk_bron_fotograf
        FOREIGN KEY (id_fotografa)
        REFERENCES fotograf(id_fotografa)
        ON DELETE RESTRICT,
    CHECK (vremya_okonchaniya > vremya_nachala)
);

CREATE TABLE oborudovanie_bronirovaniya (
    id_stroki INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_bronirovaniya INTEGER NOT NULL,
    id_oborudovaniya INTEGER NOT NULL,
    kolichestvo INTEGER NOT NULL CHECK (kolichestvo > 0),
    cena_arendy_za_chas NUMERIC(10,2) NOT NULL
        CHECK (cena_arendy_za_chas >= 0),
    CONSTRAINT fk_oborud_bron
        FOREIGN KEY (id_bronirovaniya)
        REFERENCES bronirovanie(id_bronirovaniya)
        ON DELETE RESTRICT,
    CONSTRAINT fk_oborud_vid
        FOREIGN KEY (id_oborudovaniya)
        REFERENCES oborudovanie(id_oborudovaniya)
        ON DELETE RESTRICT,
    UNIQUE (id_bronirovaniya, id_oborudovaniya)
);

CREATE TABLE zakaz (
    id_zakaza INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_bronirovaniya INTEGER NOT NULL UNIQUE,
    data_sozdaniya DATE NOT NULL DEFAULT CURRENT_DATE,
    id_sotrudnika INTEGER,
    status VARCHAR(30) NOT NULL
        CHECK (status IN ('создан', 'частично оплачен', 'оплачен', 'отменён', 'закрыт')),
    itogovaya_summa NUMERIC(12,2) NOT NULL
        CHECK (itogovaya_summa >= 0),
    CONSTRAINT fk_zakaz_bron
        FOREIGN KEY (id_bronirovaniya)
        REFERENCES bronirovanie(id_bronirovaniya)
        ON DELETE RESTRICT,
    CONSTRAINT fk_zakaz_sotrudnik
        FOREIGN KEY (id_sotrudnika)
        REFERENCES sotrudnik(id_sotrudnika)
        ON DELETE RESTRICT
);

CREATE TABLE oplata (
    id_oplaty INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_zakaza INTEGER NOT NULL,
    data_vremya TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    summa NUMERIC(12,2) NOT NULL CHECK (summa > 0),
    tip_operacii VARCHAR(20) NOT NULL
        CHECK (tip_operacii IN ('оплата', 'возврат')),
    sposob_oplaty VARCHAR(30) NOT NULL
        CHECK (sposob_oplaty IN ('наличные', 'карта', 'онлайн')),
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('ожидает', 'выполнена', 'ошибка')),
    CONSTRAINT fk_oplata_zakaz
        FOREIGN KEY (id_zakaza)
        REFERENCES zakaz(id_zakaza)
        ON DELETE RESTRICT
);





INSERT INTO dolzhnost (naimenovanie, opisanie_obyazannostey)
VALUES
('Администратор', 'Оформление бронирований, работа с клиентами и контроль оплаты'),
('Менеджер', 'Управление деятельностью фотостудии и анализ показателей'),
('Системный администратор', 'Настройка базы данных, управление доступом и резервное копирование');

INSERT INTO sotrudnik (
    familiya, imya, otchestvo,
    data_rozhdeniya, telefon, email,
    data_priema, id_dolzhnosti, status
)
VALUES
(
    'Иванова', 'Анна', 'Сергеевна',
    '1998-04-15', '+79990000001', 'anna@example.com',
    '2024-03-10',
    (SELECT id_dolzhnosti FROM dolzhnost WHERE naimenovanie = 'Администратор'),
    'работает'
),
(
    'Петров', 'Максим', 'Андреевич',
    '1995-08-20', '+79990000002', 'maksim@example.com',
    '2023-06-01',
    (SELECT id_dolzhnosti FROM dolzhnost WHERE naimenovanie = 'Менеджер'),
    'работает'
),
(
    'Сидоров', 'Илья', 'Олегович',
    '1992-11-05', '+79990000003', 'ilya@example.com',
    '2023-09-15',
    (SELECT id_dolzhnosti FROM dolzhnost WHERE naimenovanie = 'Системный администратор'),
    'работает'
);

INSERT INTO zakazchik (
    familiya, imya, telefon, email
)
VALUES
('Смирнова', 'Елена', '+79991110001', 'elena@example.com'),
('Козлов', 'Дмитрий', '+79991110002', 'dmitry@example.com'),
('Морозова', 'Алина', '+79991110003', 'alina@example.com'),
('Волков', 'Артём', '+79991110004', 'artem@example.com'),
('Новикова', 'Мария', '+79991110005', 'maria@example.com');

INSERT INTO zal (
    nazvanie, opisanie, vmestimost, cena_za_chas, status
)
VALUES
('Циклорама', 'Просторный зал с белой циклорамой', 8, 2500.00, 'доступен'),
('Лофт', 'Зал в интерьерном стиле с естественным освещением', 6, 2000.00, 'доступен'),
('Минимализм', 'Светлый зал для предметной и портретной съёмки', 4, 1500.00, 'доступен');

INSERT INTO oborudovanie (
    nazvanie, tip, obshchee_kolichestvo,
    cena_arendy_za_chas, status
)
VALUES
('Софтбокс', 'Осветительное оборудование', 5, 300.00, 'доступно'),
('Импульсная вспышка', 'Осветительное оборудование', 3, 500.00, 'доступно'),
('Отражатель', 'Светоотражающее оборудование', 6, 100.00, 'доступно'),
('Штатив', 'Крепёжное оборудование', 4, 150.00, 'доступно'),
('Фотофон', 'Фон для съёмки', 5, 200.00, 'доступно');

INSERT INTO fotograf (
    id_zakazchika,
    specializaciya,
    ssylka_na_portfolio,
    stoimost_raboty_za_chas,
    status_sotrudnichestva
)
VALUES
(
    (SELECT id_zakazchika FROM zakazchik WHERE email = 'elena@example.com'),
    'Портретная съёмка',
    'https://example.com/portfolio/elena',
    3000.00,
    'активен'
),
(
    (SELECT id_zakazchika FROM zakazchik WHERE email = 'dmitry@example.com'),
    'Предметная съёмка',
    'https://example.com/portfolio/dmitry',
    2500.00,
    'активен'
),
(
    (SELECT id_zakazchika FROM zakazchik WHERE email = 'alina@example.com'),
    'Семейная съёмка',
    'https://example.com/portfolio/alina',
    3500.00,
    'активен'
);

INSERT INTO grafik_fotografa (
    id_fotografa, data, vremya_nachala,
    vremya_okonchaniya, status_dostupnosti
)
VALUES
(
    (SELECT id_fotografa FROM fotograf
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'elena@example.com')),
    '2027-01-10', '09:00', '18:00', 'доступен'
),
(
    (SELECT id_fotografa FROM fotograf
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'dmitry@example.com')),
    '2027-01-10', '10:00', '19:00', 'доступен'
),
(
    (SELECT id_fotografa FROM fotograf
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'alina@example.com')),
    '2027-01-11', '09:00', '17:00', 'доступен'
);

INSERT INTO bronirovanie (
    id_zakazchika, id_zala, id_fotografa,
    data, vremya_nachala, vremya_okonchaniya,
    cena_zala_za_chas, status
)
VALUES
(
    (SELECT id_zakazchika FROM zakazchik WHERE email = 'elena@example.com'),
    (SELECT id_zala FROM zal WHERE nazvanie = 'Циклорама'),
    (SELECT id_fotografa FROM fotograf
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'elena@example.com')),
    '2027-01-10', '10:00', '12:00', 2500.00, 'подтверждено'
),
(
    (SELECT id_zakazchika FROM zakazchik WHERE email = 'dmitry@example.com'),
    (SELECT id_zala FROM zal WHERE nazvanie = 'Лофт'),
    (SELECT id_fotografa FROM fotograf
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'dmitry@example.com')),
    '2027-01-10', '13:00', '15:00', 2000.00, 'подтверждено'
),
(
    (SELECT id_zakazchika FROM zakazchik WHERE email = 'alina@example.com'),
    (SELECT id_zala FROM zal WHERE nazvanie = 'Минимализм'),
    (SELECT id_fotografa FROM fotograf
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'alina@example.com')),
    '2027-01-11', '11:00', '13:00', 1500.00, 'ожидает'
);

INSERT INTO oborudovanie_bronirovaniya (
    id_bronirovaniya,
    id_oborudovaniya,
    kolichestvo,
    cena_arendy_za_chas
)
VALUES
(
    (SELECT id_bronirovaniya FROM bronirovanie WHERE id_zakazchika =
        (SELECT id_zakazchika FROM zakazchik WHERE email = 'elena@example.com')),
    (SELECT id_oborudovaniya FROM oborudovanie WHERE nazvanie = 'Софтбокс'),
    2,
    300.00
),
(
    (SELECT id_bronirovaniya FROM bronirovanie WHERE id_zakazchika =
        (SELECT id_zakazchika FROM zakazchik WHERE email = 'dmitry@example.com')),
    (SELECT id_oborudovaniya FROM oborudovanie WHERE nazvanie = 'Штатив'),
    1,
    150.00
),
(
    (SELECT id_bronirovaniya FROM bronirovanie WHERE id_zakazchika =
        (SELECT id_zakazchika FROM zakazchik WHERE email = 'alina@example.com')),
    (SELECT id_oborudovaniya FROM oborudovanie WHERE nazvanie = 'Фотофон'),
    1,
    200.00
);

INSERT INTO zakaz (
    id_bronirovaniya,
    data_sozdaniya,
    id_sotrudnika,
    status,
    itogovaya_summa
)
VALUES
(
    (SELECT id_bronirovaniya FROM bronirovanie
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'elena@example.com')),
    CURRENT_DATE,
    (SELECT id_sotrudnika FROM sotrudnik WHERE familiya = 'Иванова'),
    'оплачен',
    6200.00
),
(
    (SELECT id_bronirovaniya FROM bronirovanie
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'dmitry@example.com')),
    CURRENT_DATE,
    (SELECT id_sotrudnika FROM sotrudnik WHERE familiya = 'Иванова'),
    'частично оплачен',
    4300.00
),
(
    (SELECT id_bronirovaniya FROM bronirovanie
     WHERE id_zakazchika = (SELECT id_zakazchika FROM zakazchik WHERE email = 'alina@example.com')),
    CURRENT_DATE,
    NULL,
    'создан',
    3400.00
);

INSERT INTO oplata (
    id_zakaza,
    data_vremya,
    summa,
    tip_operacii,
    sposob_oplaty,
    status
)
VALUES
(
    (SELECT id_zakaza FROM zakaz
     WHERE id_bronirovaniya = (
         SELECT id_bronirovaniya FROM bronirovanie
         WHERE id_zakazchika = (
             SELECT id_zakazchika FROM zakazchik
             WHERE email = 'elena@example.com'
         )
     )),
    CURRENT_TIMESTAMP,
    6200.00,
    'оплата',
    'карта',
    'выполнена'
),
(
    (SELECT id_zakaza FROM zakaz
     WHERE id_bronirovaniya = (
         SELECT id_bronirovaniya FROM bronirovanie
         WHERE id_zakazchika = (
             SELECT id_zakazchika FROM zakazchik
             WHERE email = 'dmitry@example.com'
         )
     )),
    CURRENT_TIMESTAMP,
    1500.00,
    'оплата',
    'онлайн',
    'выполнена'
);


SELECT * FROM zakazchik;
SELECT * FROM dolzhnost;
SELECT * FROM sotrudnik;




SELECT
    o.nazvanie,
    o.tip
FROM oborudovanie o
LEFT JOIN oborudovanie_bronirovaniya ob
    ON o.id_oborudovaniya = ob.id_oborudovaniya
WHERE ob.id_oborudovaniya IS NULL
ORDER BY o.nazvanie;


SELECT
    status,
    COUNT(*) AS kolichestvo
FROM bronirovanie
GROUP BY status
ORDER BY kolichestvo DESC;

SELECT
    zal.nazvanie AS nazvanie_zala,
    b.data,
    z.familiya AS familiya_zakazchika,
    z.imya AS imya_zakazchika,
    fz.familiya AS familiya_fotografa,
    fz.imya AS imya_fotografa
FROM bronirovanie b
JOIN zakazchik z ON b.id_zakazchika = z.id_zakazchika
JOIN zal ON b.id_zala = zal.id_zala
LEFT JOIN fotograf f ON b.id_fotografa = f.id_fotografa
LEFT JOIN zakazchik fz ON f.id_zakazchika = fz.id_zakazchika
ORDER BY b.data;


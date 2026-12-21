#!/usr/bin/env python3
"""Generates the packages of values as languages other than English write them: common-de, common-fr and so on.

Each package gives the types of `common-en` under the same names and with the same values: Number, Percent, Money,
Date and DateRange. So a result does not depend on the language of the document, and a spec changes its
language by the package it names. What differs from language to language is in the table below; everything
else is written once, in this file. After a run, review the diff and run the tests of each package.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
COMMON = 'texomy.common:1.0.0'

# The spaces that group digits: a space, a no-break space, a narrow no-break space and a thin space.
SPACES = '[ \\x{A0}\\x{202F}\\x{2009}]'

# The space between a number and its sign: a space or a no-break one.
GAP = '[ \\x{A0}\\x{202F}]'

MONTH_KEYS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
UNIT_KEYS = ['Hour', 'Day', 'Week', 'Month', 'Item']
UNIT_VALUES = {'Hour': 'hour', 'Day': 'day', 'Week': 'week', 'Month': 'month', 'Item': 'unit'}

LANGUAGES = {
    'de': {
        'language': 'German',
        'group': '\\.',
        'months': [
            ['Januar', 'Jänner', 'Jan\\.?'], ['Februar', 'Feber', 'Feb\\.?'], ['März', 'Maerz', 'Mär\\.?', 'Mrz\\.?'],
            ['April', 'Apr\\.?'], ['Mai'], ['Juni', 'Jun\\.?'], ['Juli', 'Jul\\.?'], ['August', 'Aug\\.?'],
            ['September', 'Sept?\\.?'], ['Oktober', 'Okt\\.?'], ['November', 'Nov\\.?'], ['Dezember', 'Dez\\.?'],
        ],
        'weekday': '(Mon|Diens|Donners|Frei|Sams|Sonn)tag|Mittwoch|Sonnabend|(Mo|Di|Mi|Do|Fr|Sa|So)\\.?',
        'weekday_link': ',? (den |dem )?',
        'lead': '', 'day_suffix': '\\.?', 'day_month': ' ?', 'month_year': ',? ', 'post': '',
        'till': ' +(bis|bis zum) +',
        'from': '(vom|von|ab)',
        'percent': 'Prozent|v\\. ?H\\.',
        'per': ' pro | je ',
        'units': {'Hour': ['Stunden?', 'Std\\.?', 'h'], 'Day': ['Tag', 'Tage'], 'Week': ['Wochen?'],
                  'Month': ['Monat', 'Monate'], 'Item': ['Stück', 'Stk\\.?', 'St\\.?']},
        'currencies': {'Euro': (['Euro'], 'EUR'), 'Franken': (['Franken', 'sFr\\.?', 'Fr\\.'], 'CHF')},
        'samples': {
            'number': ('1.234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12.000', 12000),
            'percent': ('19 %', 19), 'percent_word': ('7,5 Prozent', 7.5),
            'money': ('1.234,56 €', 1234.56, 'EUR'), 'money_before': ('EUR 99,90', 99.9, 'EUR'),
            'money_word': ('250 Euro', 250, 'EUR'), 'negative': ('-45,00 €', -45.0, 'EUR'),
            'rate': ('85,00 € pro Stunde', 85.0, 'EUR', 'hour'),
            'date': ('19. Dezember 2024', '2024-12-19'), 'date_weekday': ('Donnerstag, den 19. Dezember 2024', '2024-12-19'),
            'date_short': ('3. Mär. 2025', '2025-03-03'),
            'range': ('vom 01.07.2024 bis 31.07.2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1. – 15. Dezember 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1. Juli bis 31. August 2024', '2024-07-01', '2024-08-31'),
            'day': '{d}. {m} 2024',
        },
        'examples': '1.234,56, 19 %, 1.234,56 €, 19. Dezember 2024, 19.12.2024',
    },
    'fr': {
        'language': 'French',
        'group': SPACES,
        'months': [
            ['janvier', 'janv\\.?'], ['février', 'fevrier', 'févr\\.?', 'fév\\.?'], ['mars'], ['avril', 'avr\\.?'], ['mai'],
            ['juin'], ['juillet', 'juil\\.?'], ['août', 'aout'], ['septembre', 'sept\\.?'], ['octobre', 'oct\\.?'],
            ['novembre', 'nov\\.?'], ['décembre', 'decembre', 'déc\\.?'],
        ],
        'weekday': '(lun|mar|mercre|jeu|vendre|same)di|dimanche|(lun|mar|mer|jeu|ven|sam|dim)\\.?',
        'weekday_link': ',? ',
        'lead': '(le )?', 'day_suffix': '(er)?', 'day_month': ' ', 'month_year': ' ', 'post': '',
        'till': ' +(au|à|jusqu\'au) +',
        'from': '(du|de)',
        'percent': 'pour cent',
        'per': ' par | de l\'',
        'units': {'Hour': ['heures?', 'h'], 'Day': ['jours?', 'j'], 'Week': ['semaines?'], 'Month': ['mois'],
                  'Item': ['unités?', 'pièces?', 'pce?s?']},
        'currencies': {'Euro': (['euros?'], 'EUR'), 'Franc': (['francs suisses', 'FS'], 'CHF')},
        'samples': {
            'number': ('1 234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12 000', 12000),
            'percent': ('20 %', 20), 'percent_word': ('7,5 pour cent', 7.5),
            'money': ('1 234,56 €', 1234.56, 'EUR'), 'money_before': ('EUR 99,90', 99.9, 'EUR'),
            'money_word': ('250 euros', 250, 'EUR'), 'negative': ('-45,00 €', -45.0, 'EUR'),
            'rate': ('85,00 € par heure', 85.0, 'EUR', 'hour'),
            'date': ('19 décembre 2024', '2024-12-19'), 'date_weekday': ('jeudi 19 décembre 2024', '2024-12-19'),
            'date_short': ('le 1er mars 2025', '2025-03-01'),
            'range': ('du 01/07/2024 au 31/07/2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1er – 15 décembre 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1er juillet au 31 août 2024', '2024-07-01', '2024-08-31'),
            'day': '{d} {m} 2024',
        },
        'examples': '1 234,56, 20 %, 1 234,56 €, 19 décembre 2024, 19/12/2024',
    },
    'es': {
        'language': 'Spanish',
        'group': '\\.',
        'months': [
            ['enero', 'ene\\.?'], ['febrero', 'feb\\.?'], ['marzo', 'mar\\.?'], ['abril', 'abr\\.?'], ['mayo', 'may\\.?'],
            ['junio', 'jun\\.?'], ['julio', 'jul\\.?'], ['agosto', 'ago\\.?'], ['septiembre', 'setiembre', 'sept?\\.?', 'set\\.?'],
            ['octubre', 'oct\\.?'], ['noviembre', 'nov\\.?'], ['diciembre', 'dic\\.?'],
        ],
        'weekday': 'lunes|martes|miércoles|miercoles|jueves|viernes|sábado|sabado|domingo|(lun|mar|mié|mie|jue|vie|sáb|sab|dom)\\.?',
        'weekday_link': ',? ',
        'lead': '(el )?', 'day_suffix': '', 'day_month': ' (de )?', 'month_year': ',? (del? )?', 'post': '',
        'till': ' +(al|a|hasta|hasta el) +',
        'from': '(del|desde el|desde|de)',
        'percent': 'por ciento',
        'per': ' por | la | el | al | a la ',
        'units': {'Hour': ['horas?', 'h'], 'Day': ['días?', 'dias?'], 'Week': ['semanas?'], 'Month': ['mes', 'meses'],
                  'Item': ['unidad', 'unidades', 'uds?\\.?', 'pzas?\\.?']},
        'currencies': {'Euro': (['euros?'], 'EUR')},
        'samples': {
            'number': ('1.234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12.000', 12000),
            'percent': ('21 %', 21), 'percent_word': ('7,5 por ciento', 7.5),
            'money': ('1.234,56 €', 1234.56, 'EUR'), 'money_before': ('EUR 99,90', 99.9, 'EUR'),
            'money_word': ('250 euros', 250, 'EUR'), 'negative': ('-45,00 €', -45.0, 'EUR'),
            'rate': ('85,00 € por hora', 85.0, 'EUR', 'hour'),
            'date': ('19 de diciembre de 2024', '2024-12-19'), 'date_weekday': ('jueves, 19 de diciembre de 2024', '2024-12-19'),
            'date_short': ('3 mar. 2025', '2025-03-03'),
            'range': ('del 01/07/2024 al 31/07/2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1 – 15 de diciembre de 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1 de julio al 31 de agosto de 2024', '2024-07-01', '2024-08-31'),
            'day': '{d} de {m} de 2024',
        },
        'examples': '1.234,56, 21 %, 1.234,56 €, 19 de diciembre de 2024, 19/12/2024',
    },
    'it': {
        'language': 'Italian',
        'group': '\\.',
        'months': [
            ['gennaio', 'gen\\.?'], ['febbraio', 'feb\\.?'], ['marzo', 'mar\\.?'], ['aprile', 'apr\\.?'], ['maggio', 'mag\\.?'],
            ['giugno', 'giu\\.?'], ['luglio', 'lug\\.?'], ['agosto', 'ago\\.?'], ['settembre', 'sett?\\.?'], ['ottobre', 'ott\\.?'],
            ['novembre', 'nov\\.?'], ['dicembre', 'dic\\.?'],
        ],
        'weekday': '(lune|marte|mercole|giove|vener)dì|(lune|marte|mercole|giove|vener)di|sabato|domenica|(lun|mar|mer|gio|ven|sab|dom)\\.?',
        'weekday_link': ',? ',
        'lead': '(il )?', 'day_suffix': '°?', 'day_month': ' ', 'month_year': ' ', 'post': '',
        'till': ' +(al|a|fino al) +',
        'from': '(dal|da)',
        'percent': 'per cento',
        'per': ' per | all\'| al | a ',
        'units': {'Hour': ['ora', 'ore', 'h'], 'Day': ['giorno', 'giorni', 'gg\\.?'], 'Week': ['settimana', 'settimane'],
                  'Month': ['mese', 'mesi'], 'Item': ['unità', 'pezzo', 'pezzi', 'pz\\.?', 'cad\\.?']},
        'currencies': {'Euro': (['euro'], 'EUR')},
        'samples': {
            'number': ('1.234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12.000', 12000),
            'percent': ('22 %', 22), 'percent_word': ('7,5 per cento', 7.5),
            'money': ('1.234,56 €', 1234.56, 'EUR'), 'money_before': ('€ 99,90', 99.9, 'EUR'),
            'money_word': ('250 euro', 250, 'EUR'), 'negative': ('-45,00 €', -45.0, 'EUR'),
            'rate': ('85,00 € per ora', 85.0, 'EUR', 'hour'),
            'date': ('19 dicembre 2024', '2024-12-19'), 'date_weekday': ('giovedì 19 dicembre 2024', '2024-12-19'),
            'date_short': ('1° mar. 2025', '2025-03-01'),
            'range': ('dal 01/07/2024 al 31/07/2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1 – 15 dicembre 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1 luglio al 31 agosto 2024', '2024-07-01', '2024-08-31'),
            'day': '{d} {m} 2024',
        },
        'examples': '1.234,56, 22 %, € 1.234,56, 19 dicembre 2024, 19/12/2024',
    },
    'nl': {
        'language': 'Dutch',
        'group': '\\.',
        'months': [
            ['januari', 'jan\\.?'], ['februari', 'feb\\.?'], ['maart', 'mrt\\.?'], ['april', 'apr\\.?'], ['mei'], ['juni', 'jun\\.?'],
            ['juli', 'jul\\.?'], ['augustus', 'aug\\.?'], ['september', 'sept?\\.?'], ['oktober', 'okt\\.?'], ['november', 'nov\\.?'],
            ['december', 'dec\\.?'],
        ],
        'weekday': '(maan|dins|woens|donder|vrij|zater|zon)dag|(ma|di|wo|do|vr|za|zo)\\.?',
        'weekday_link': ',? ',
        'lead': '', 'day_suffix': '', 'day_month': ' ', 'month_year': ' ', 'post': '',
        'till': ' +(tot en met|t/m|tot) +',
        'from': '(van|vanaf)',
        'percent': 'procent',
        'per': ' per ',
        'units': {'Hour': ['uur', 'u'], 'Day': ['dag', 'dagen'], 'Week': ['week', 'weken'], 'Month': ['maand', 'maanden', 'mnd\\.?'],
                  'Item': ['stuks?', 'st\\.?']},
        'currencies': {'Euro': (['euro'], 'EUR')},
        'samples': {
            'number': ('1.234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12.000', 12000),
            'percent': ('21%', 21), 'percent_word': ('7,5 procent', 7.5),
            'money': ('€ 1.234,56', 1234.56, 'EUR'), 'money_before': ('EUR 99,90', 99.9, 'EUR'),
            'money_word': ('250 euro', 250, 'EUR'), 'negative': ('-€ 45,00', -45.0, 'EUR'),
            'rate': ('€ 85,00 per uur', 85.0, 'EUR', 'hour'),
            'date': ('19 december 2024', '2024-12-19'), 'date_weekday': ('donderdag 19 december 2024', '2024-12-19'),
            'date_short': ('3 mrt. 2025', '2025-03-03'),
            'range': ('van 01-07-2024 tot en met 31-07-2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1 – 15 december 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1 juli t/m 31 augustus 2024', '2024-07-01', '2024-08-31'),
            'day': '{d} {m} 2024',
        },
        'examples': '1.234,56, 21%, € 1.234,56, 19 december 2024, 19-12-2024',
    },
    'pt': {
        'language': 'Portuguese',
        'group': '\\.',
        'months': [
            ['janeiro', 'jan\\.?'], ['fevereiro', 'fev\\.?'], ['março', 'marco', 'mar\\.?'], ['abril', 'abr\\.?'], ['maio', 'mai\\.?'],
            ['junho', 'jun\\.?'], ['julho', 'jul\\.?'], ['agosto', 'ago\\.?'], ['setembro', 'set\\.?'], ['outubro', 'out\\.?'],
            ['novembro', 'nov\\.?'], ['dezembro', 'dez\\.?'],
        ],
        'weekday': '(segunda|terça|terca|quarta|quinta|sexta)(-feira)?|sábado|sabado|domingo|(seg|ter|qua|qui|sex|sáb|sab|dom)\\.?',
        'weekday_link': ',? ',
        'lead': '', 'day_suffix': 'º?', 'day_month': ' (de )?', 'month_year': ' (de )?', 'post': '',
        'till': ' +(a|até|ate|ao) +',
        'from': '(de|desde)',
        'percent': 'por cento',
        'per': ' por | a | ao ',
        'units': {'Hour': ['horas?', 'h'], 'Day': ['dias?'], 'Week': ['semanas?'], 'Month': ['mês', 'mes', 'meses'],
                  'Item': ['unidades?', 'un\\.?', 'peças?', 'pçs?\\.?']},
        'currencies': {'Euro': (['euros?'], 'EUR'), 'Real': (['reais', 'real'], 'BRL')},
        'samples': {
            'number': ('1.234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12.000', 12000),
            'percent': ('23 %', 23), 'percent_word': ('7,5 por cento', 7.5),
            'money': ('1.234,56 €', 1234.56, 'EUR'), 'money_before': ('EUR 99,90', 99.9, 'EUR'),
            'money_word': ('250 reais', 250, 'BRL'), 'negative': ('-45,00 €', -45.0, 'EUR'),
            'rate': ('85,00 € por hora', 85.0, 'EUR', 'hour'),
            'date': ('19 de dezembro de 2024', '2024-12-19'), 'date_weekday': ('quinta-feira, 19 de dezembro de 2024', '2024-12-19'),
            'date_short': ('1º mar. 2025', '2025-03-01'),
            'range': ('de 01/07/2024 a 31/07/2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1 – 15 de dezembro de 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1 de julho a 31 de agosto de 2024', '2024-07-01', '2024-08-31'),
            'day': '{d} de {m} de 2024',
        },
        'examples': '1.234,56, 23 %, 1.234,56 €, 19 de dezembro de 2024, 19/12/2024',
    },
    'pl': {
        'language': 'Polish',
        'group': SPACES,
        'months': [
            ['stycznia', 'styczeń', 'sty\\.?'], ['lutego', 'luty', 'lut\\.?'], ['marca', 'marzec', 'mar\\.?'],
            ['kwietnia', 'kwiecień', 'kwi\\.?'], ['maja', 'maj'], ['czerwca', 'czerwiec', 'cze\\.?'], ['lipca', 'lipiec', 'lip\\.?'],
            ['sierpnia', 'sierpień', 'sie\\.?'], ['września', 'wrzesień', 'wrz\\.?'], ['października', 'październik', 'paź\\.?'],
            ['listopada', 'listopad', 'lis\\.?'], ['grudnia', 'grudzień', 'gru\\.?'],
        ],
        'weekday': 'poniedziałek|wtorek|środa|czwartek|piątek|sobota|niedziela|(pon|wt|śr|czw|pt|sob|niedz)\\.?',
        'weekday_link': ',? ',
        'lead': '', 'day_suffix': '', 'day_month': ' ', 'month_year': ' ', 'post': '( r\\.| roku)?',
        'till': ' +(do) +',
        'from': '(od)',
        'percent': 'procent|proc\\.',
        'per': ' za | na ',
        'units': {'Hour': ['godzinę', 'godzina', 'godz\\.?', 'h'], 'Day': ['dzień', 'dni'], 'Week': ['tydzień', 'tyg\\.?'],
                  'Month': ['miesiąc', 'mies\\.?', 'm-c'], 'Item': ['sztukę', 'sztuka', 'szt\\.?']},
        'currencies': {'Zloty': (['złotych', 'złote', 'złoty'], 'PLN'), 'Euro': (['euro'], 'EUR')},
        'samples': {
            'number': ('1 234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12 000', 12000),
            'percent': ('23%', 23), 'percent_word': ('7,5 procent', 7.5),
            'money': ('1 234,56 zł', 1234.56, 'PLN'), 'money_before': ('PLN 99,90', 99.9, 'PLN'),
            'money_word': ('250 złotych', 250, 'PLN'), 'negative': ('-45,00 zł', -45.0, 'PLN'),
            'rate': ('85,00 zł za godzinę', 85.0, 'PLN', 'hour'),
            'date': ('19 grudnia 2024', '2024-12-19'), 'date_weekday': ('czwartek, 19 grudnia 2024 r.', '2024-12-19'),
            'date_short': ('3 mar. 2025', '2025-03-03'),
            'range': ('od 01.07.2024 do 31.07.2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1 – 15 grudnia 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1 lipca do 31 sierpnia 2024 r.', '2024-07-01', '2024-08-31'),
            'day': '{d} {m} 2024',
        },
        'examples': '1 234,56, 23%, 1 234,56 zł, 19 grudnia 2024 r., 19.12.2024',
    },
    'uk': {
        'language': 'Ukrainian',
        'group': SPACES,
        'months': [
            ['січня', 'січень', 'січ\\.?'], ['лютого', 'лютий', 'лют\\.?'], ['березня', 'березень', 'бер\\.?'],
            ['квітня', 'квітень', 'квіт\\.?', 'кв\\.?'], ['травня', 'травень', 'трав\\.?'], ['червня', 'червень', 'черв\\.?'],
            ['липня', 'липень', 'лип\\.?'], ['серпня', 'серпень', 'серп\\.?'], ['вересня', 'вересень', 'вер\\.?'],
            ['жовтня', 'жовтень', 'жовт\\.?'], ['листопада', 'листопад', 'лист\\.?'], ['грудня', 'грудень', 'груд\\.?'],
        ],
        'weekday': 'понеділок|вівторок|середа|четвер|п\'ятниця|п’ятниця|субота|неділя|(пн|вт|ср|чт|пт|сб|нд)\\.?',
        'weekday_link': ',? ',
        'lead': '', 'day_suffix': '', 'day_month': ' ', 'month_year': ' ', 'post': '( р\\.| року)?',
        'till': ' +(до|по) +',
        'from': '(з|від)',
        'percent': 'відсотків|відсотки|відсотка|відсоток',
        'per': ' за | на ',
        'units': {'Hour': ['годину', 'година', 'год\\.?'], 'Day': ['день', 'добу'], 'Week': ['тиждень', 'тиж\\.?'],
                  'Month': ['місяць', 'міс\\.?'], 'Item': ['штуку', 'штука', 'шт\\.?', 'од\\.?']},
        'currencies': {'Hryvnia': (['гривень', 'гривні', 'гривня', 'грн\\.?'], 'UAH'), 'Euro': (['євро'], 'EUR'),
                       'Dollar': (['доларів США', 'долари США', 'дол\\. США'], 'USD')},
        'samples': {
            'number': ('1 234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12 000', 12000),
            'percent': ('20%', 20), 'percent_word': ('7,5 відсотка', 7.5),
            'money': ('1 234,56 грн', 1234.56, 'UAH'), 'money_before': ('UAH 99,90', 99.9, 'UAH'),
            'money_word': ('250 гривень', 250, 'UAH'), 'negative': ('-45,00 грн', -45.0, 'UAH'),
            'rate': ('85,00 грн за годину', 85.0, 'UAH', 'hour'),
            'date': ('19 грудня 2024', '2024-12-19'), 'date_weekday': ('четвер, 19 грудня 2024 р.', '2024-12-19'),
            'date_short': ('3 бер. 2025', '2025-03-03'),
            'range': ('з 01.07.2024 по 31.07.2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1 – 15 грудня 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1 липня до 31 серпня 2024 року', '2024-07-01', '2024-08-31'),
            'day': '{d} {m} 2024',
        },
        'examples': '1 234,56, 20%, 1 234,56 грн, 19 грудня 2024 р., 19.12.2024',
    },
    'sv': {
        'language': 'Swedish',
        'group': SPACES,
        'months': [
            ['januari', 'jan\\.?'], ['februari', 'feb\\.?'], ['mars', 'mar\\.?'], ['april', 'apr\\.?'], ['maj'], ['juni', 'jun\\.?'],
            ['juli', 'jul\\.?'], ['augusti', 'aug\\.?'], ['september', 'sept?\\.?'], ['oktober', 'okt\\.?'], ['november', 'nov\\.?'],
            ['december', 'dec\\.?'],
        ],
        'weekday': '(mån|tis|ons|tors|fre|lör|sön)dag|(mån|tis|ons|tors|fre|lör|sön)\\.?',
        'weekday_link': ',? (den )?',
        'lead': '(den )?', 'day_suffix': '', 'day_month': ' ', 'month_year': ' ', 'post': '',
        'till': ' +(till och med|t\\.o\\.m\\.|till) +',
        'from': '(från och med|fr\\.o\\.m\\.|från)',
        'percent': 'procent',
        'per': ' per ',
        'units': {'Hour': ['timmar', 'timme', 'tim\\.?', 'h'], 'Day': ['dag', 'dagar'], 'Week': ['vecka', 'veckor'],
                  'Month': ['månad', 'månader', 'mån\\.?'], 'Item': ['styck', 'st\\.?']},
        'currencies': {'Krona': (['kronor', 'krona', 'kr\\.?', ':-'], 'SEK'), 'Euro': (['euro'], 'EUR')},
        'samples': {
            'number': ('1 234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12 000', 12000),
            'percent': ('25 %', 25), 'percent_word': ('7,5 procent', 7.5),
            'money': ('1 234,56 kr', 1234.56, 'SEK'), 'money_before': ('SEK 99,90', 99.9, 'SEK'),
            'money_word': ('250 kronor', 250, 'SEK'), 'negative': ('-45,00 kr', -45.0, 'SEK'),
            'rate': ('850,00 kr per timme', 850.0, 'SEK', 'hour'),
            'date': ('19 december 2024', '2024-12-19'), 'date_weekday': ('torsdag den 19 december 2024', '2024-12-19'),
            'date_short': ('3 mar. 2025', '2025-03-03'),
            'range': ('från 2024-07-01 till 2024-07-31', '2024-07-01', '2024-07-31'),
            'range_days': ('1 – 15 december 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1 juli till 31 augusti 2024', '2024-07-01', '2024-08-31'),
            'day': '{d} {m} 2024',
        },
        'examples': '1 234,56, 25 %, 1 234,56 kr, 19 december 2024, 2024-12-19',
    },
    'da': {
        'language': 'Danish',
        'group': '\\.',
        'months': [
            ['januar', 'jan\\.?'], ['februar', 'feb\\.?'], ['marts', 'mar\\.?'], ['april', 'apr\\.?'], ['maj'], ['juni', 'jun\\.?'],
            ['juli', 'jul\\.?'], ['august', 'aug\\.?'], ['september', 'sept?\\.?'], ['oktober', 'okt\\.?'], ['november', 'nov\\.?'],
            ['december', 'dec\\.?'],
        ],
        'weekday': '(man|tirs|ons|tors|fre|lør|søn)dag|(man|tirs|ons|tors|fre|lør|søn)\\.?',
        'weekday_link': ',? (den |d\\. )?',
        'lead': '(den |d\\. )?', 'day_suffix': '\\.?', 'day_month': ' ', 'month_year': ' ', 'post': '',
        'till': ' +(til og med|t\\.o\\.m\\.|til) +',
        'from': '(fra og med|fra)',
        'percent': 'procent|pct\\.?',
        'per': ' pr\\. | per ',
        'units': {'Hour': ['timer', 'time', 't'], 'Day': ['dag', 'dage'], 'Week': ['uge', 'uger'],
                  'Month': ['måned', 'måneder', 'md\\.?'], 'Item': ['styk', 'stk\\.?']},
        'currencies': {'Krone': (['kroner', 'krone', 'kr\\.?'], 'DKK'), 'Euro': (['euro'], 'EUR')},
        'samples': {
            'number': ('1.234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12.000', 12000),
            'percent': ('25 %', 25), 'percent_word': ('7,5 procent', 7.5),
            'money': ('1.234,56 kr.', 1234.56, 'DKK'), 'money_before': ('DKK 99,90', 99.9, 'DKK'),
            'money_word': ('250 kroner', 250, 'DKK'), 'negative': ('-45,00 kr.', -45.0, 'DKK'),
            'rate': ('850,00 kr. pr. time', 850.0, 'DKK', 'hour'),
            'date': ('19. december 2024', '2024-12-19'), 'date_weekday': ('torsdag den 19. december 2024', '2024-12-19'),
            'date_short': ('3. mar. 2025', '2025-03-03'),
            'range': ('fra 01.07.2024 til 31.07.2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1. – 15. december 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1. juli til 31. august 2024', '2024-07-01', '2024-08-31'),
            'day': '{d}. {m} 2024',
        },
        'examples': '1.234,56, 25 %, 1.234,56 kr., 19. december 2024, 19.12.2024',
    },
    'nb': {
        'language': 'Norwegian',
        'group': SPACES,
        'months': [
            ['januar', 'jan\\.?'], ['februar', 'feb\\.?'], ['mars', 'mar\\.?'], ['april', 'apr\\.?'], ['mai'], ['juni', 'jun\\.?'],
            ['juli', 'jul\\.?'], ['august', 'aug\\.?'], ['september', 'sept?\\.?'], ['oktober', 'okt\\.?'], ['november', 'nov\\.?'],
            ['desember', 'des\\.?'],
        ],
        'weekday': '(man|tirs|ons|tors|fre|lør|søn)dag|(man|tir|ons|tor|fre|lør|søn)\\.?',
        'weekday_link': ',? (den )?',
        'lead': '(den )?', 'day_suffix': '\\.?', 'day_month': ' ', 'month_year': ' ', 'post': '',
        'till': ' +(til og med|t\\.o\\.m\\.|til) +',
        'from': '(fra og med|f\\.o\\.m\\.|fra)',
        'percent': 'prosent',
        'per': ' pr\\. | per ',
        'units': {'Hour': ['timer', 'time', 't'], 'Day': ['dag', 'dager'], 'Week': ['uke', 'uker'],
                  'Month': ['måned', 'måneder', 'mnd\\.?'], 'Item': ['stykk', 'stk\\.?']},
        'currencies': {'Krone': (['kroner', 'krone', 'kr\\.?'], 'NOK'), 'Euro': (['euro'], 'EUR')},
        'samples': {
            'number': ('1 234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12 000', 12000),
            'percent': ('25 %', 25), 'percent_word': ('7,5 prosent', 7.5),
            'money': ('1 234,56 kr', 1234.56, 'NOK'), 'money_before': ('NOK 99,90', 99.9, 'NOK'),
            'money_word': ('250 kroner', 250, 'NOK'), 'negative': ('-45,00 kr', -45.0, 'NOK'),
            'rate': ('850,00 kr per time', 850.0, 'NOK', 'hour'),
            'date': ('19. desember 2024', '2024-12-19'), 'date_weekday': ('torsdag 19. desember 2024', '2024-12-19'),
            'date_short': ('3. mar. 2025', '2025-03-03'),
            'range': ('fra 01.07.2024 til 31.07.2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1. – 15. desember 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1. juli til 31. august 2024', '2024-07-01', '2024-08-31'),
            'day': '{d}. {m} 2024',
        },
        'examples': '1 234,56, 25 %, 1 234,56 kr, 19. desember 2024, 19.12.2024',
    },
    'cs': {
        'language': 'Czech',
        'group': SPACES,
        'months': [
            ['ledna', 'leden', 'led\\.?'], ['února', 'únor', 'úno\\.?'], ['března', 'březen', 'bře\\.?'], ['dubna', 'duben', 'dub\\.?'],
            ['května', 'květen', 'kvě\\.?'], ['června', 'červen', 'čvn\\.?'], ['července', 'červenec', 'čvc\\.?'],
            ['srpna', 'srpen', 'srp\\.?'], ['září', 'zář\\.?'], ['října', 'říjen', 'říj\\.?'], ['listopadu', 'listopad', 'lis\\.?'],
            ['prosince', 'prosinec', 'pro\\.?'],
        ],
        'weekday': 'pondělí|úterý|středa|čtvrtek|pátek|sobota|neděle|(po|út|st|čt|pá|so|ne)\\.?',
        'weekday_link': ',? ',
        'lead': '', 'day_suffix': '\\.?', 'day_month': ' ', 'month_year': ' ', 'post': '',
        'till': ' +(do) +',
        'from': '(od)',
        'percent': 'procenta|procento|procent',
        'per': ' za | na ',
        'units': {'Hour': ['hodinu', 'hodina', 'hod\\.?'], 'Day': ['den', 'dny'], 'Week': ['týden', 'týd\\.?'],
                  'Month': ['měsíc', 'měs\\.?'], 'Item': ['kus', 'kusy', 'ks']},
        'currencies': {'Koruna': (['korun', 'koruny', 'koruna'], 'CZK'), 'Euro': (['euro', 'eur'], 'EUR')},
        'samples': {
            'number': ('1 234,56', 1234.56), 'plain': ('1234,5', 1234.5), 'whole': ('12 000', 12000),
            'percent': ('21 %', 21), 'percent_word': ('7,5 procenta', 7.5),
            'money': ('1 234,56 Kč', 1234.56, 'CZK'), 'money_before': ('CZK 99,90', 99.9, 'CZK'),
            'money_word': ('250 korun', 250, 'CZK'), 'negative': ('-45,00 Kč', -45.0, 'CZK'),
            'rate': ('850,00 Kč za hodinu', 850.0, 'CZK', 'hour'),
            'date': ('19. prosince 2024', '2024-12-19'), 'date_weekday': ('čtvrtek 19. prosince 2024', '2024-12-19'),
            'date_short': ('3. bře. 2025', '2025-03-03'),
            'range': ('od 01.07.2024 do 31.07.2024', '2024-07-01', '2024-07-31'),
            'range_days': ('1. – 15. prosince 2024', '2024-12-01', '2024-12-15'),
            'range_months': ('1. července do 31. srpna 2024', '2024-07-01', '2024-08-31'),
            'day': '{d}. {m} 2024',
        },
        'examples': '1 234,56, 21 %, 1 234,56 Kč, 19. prosince 2024, 19.12.2024',
    },
}


def patterns(items):
    """A list of patterns as YAML flow: [ 'a', 'b' ]."""
    return '[ ' + ', '.join(quote(item) for item in items) + ' ]'


def quote(text):
    return "'" + text.replace("'", "''") + "'"


def numbers(code, lang):
    group = lang['group']
    shown = lang['samples']['number'][0]
    caveat = '' if group != SPACES else ' A space, no-break or not, separates groups of\n# three digits, so of two numbers one space apart the second joins the first when it has three digits.'
    return f'''# Numbers as {lang['language']} writes them, with optional thousands separators and a fraction after a comma:
# {shown}, 48, 0,75. The value is the number.{caveat}

$find: [ 'Number' ]

Number:
  $fields:
    whole: Digits
    head: Head
    groups: {{ $type: 'Group[]', $separator: {quote(group)} }}
    fraction: Digits
  $patterns: {quote(f'(#{{head}}{group}#{{groups}}|#{{whole}})(,#{{fraction}})?')}
  $value: {{ $decimal: '[#{{head}}#{{groups}}][#{{whole}}][.#{{fraction}}]' }}

Digits: '\\d+'

Head: '\\d{{1,3}}'

Group: '\\d{{3}}'
'''


def percents(code, lang):
    s = lang['samples']
    return f'''# Percentages as {lang['language']} writes them: {s['percent'][0]}, {s['percent_word'][0]}, -3%. The value is the number.

$imports: [ 'numbers' ]
$find: [ 'Percent' ]

Percent:
  $flags: [ CASE_INSENSITIVE ]
  $fields: {{ minus: Minus, number: Number }}
  $patterns: {quote(f"(\\B#{{minus}})?#{{number}}{GAP}?(%|{lang['percent']})")}
  $value: {{ $decimal: '[#{{minus}}]#{{number}}' }}

Minus: '[-−]'
'''


def money(code, lang):
    s = lang['samples']
    per = lang['per']
    words = '\n'.join(
        f"Currency::{key}: {{ $flags: [ CASE_INSENSITIVE ], $patterns: {patterns(forms)}, $value: {quote(iso)} }}"
        for key, (forms, iso) in lang['currencies'].items())
    units = '\n\n'.join(
        f"RateUnit::{key}: {{ $patterns: {patterns(lang['units'][key])}, $value: {quote(UNIT_VALUES[key])} }}"
        for key in UNIT_KEYS)
    return f'''# Amounts of money as {lang['language']} writes them, with their currency: {s['money'][0]}, {s['money_before'][0]},
# {s['money_word'][0]}, {s['negative'][0]}, {s['rate'][0]}. The value is the amount and the ISO 4217 code of the currency.

$imports: [ 'common:currencies', 'numbers' ]
$find: [ 'Money' ]

# The currencies by the words of the language, besides the codes and signs of every language.
{words}

Money:
  $fields: {{ amount: Number, currency: Currency }}
  $value: {{ amount: {{ $decimal: '#{{amount}}' }}, currency: '#{{currency}}' }}

# A price for one unit of time or work.
Money::Rate:
  $flags: [ CASE_INSENSITIVE ]
  $fields: {{ per: RateUnit }}
  $patterns: {quote(f'(#{{currency}}{GAP}?#{{amount}}|#{{amount}}{GAP}?#{{currency}})( ?/ ?|{per})#{{per}}')}
  $value: {{ amount: {{ $decimal: '#{{amount}}' }}, currency: '#{{currency}}', per: '#{{per}}' }}

# A minus before the amount or the currency, or parentheses around both: the value is below zero. A hyphen
# after a digit, as in a range, is not a minus.
Money::Negative:
  $patterns:
    - {quote(f'\\B[-−]#{{currency}}{GAP}?#{{amount}}')}
    - {quote(f'#{{currency}}{GAP}?[-−]#{{amount}}')}
    - {quote(f'\\B[-−]#{{amount}}{GAP}?#{{currency}}')}
    - {quote(f'\\((#{{currency}}{GAP}?#{{amount}}|#{{amount}}{GAP}?#{{currency}})\\)')}
  $value: {{ amount: {{ $decimal: '-#{{amount}}' }}, currency: '#{{currency}}' }}

# In a column the currency may stand at its left edge, away from the digits.
Money::Amount:
  $patterns:
    - {quote(f'#{{amount}}{GAP}?#{{currency}}')}
    - {quote(f'#{{currency}}{GAP}*#{{amount}}')}

RateUnit:
  $flags: [ CASE_INSENSITIVE ]

{units}
'''


def dates(code, lang):
    s = lang['samples']
    months = '\n'.join(
        f"Month::Name::{key}: {{ $patterns: {patterns(forms)}, $value: '{index + 1:02}' }}"
        for index, (key, forms) in enumerate(zip(MONTH_KEYS, lang['months'])))
    lead, suffix, dm, my, post = lang['lead'], lang['day_suffix'], lang['day_month'], lang['month_year'], lang['post']
    single = f"(${{Weekday}}{lang['weekday_link']})?{lead}#{{day}}{suffix}{dm}#{{month}}{my}#{{year}}{post}"
    days = f"{lead}#{{startDay}}{suffix}${{Till}}#{{endDay}}{suffix}{dm}#{{month}}{my}#{{year}}{post}"
    both = f"{lead}#{{startDay}}{suffix}{dm}#{{startMonth}}${{Till}}{lead}#{{endDay}}{suffix}{dm}#{{endMonth}}{my}#{{year}}{post}"
    return f'''# Calendar dates as {lang['language']} writes them, with the day first and the month as a number or a name:
# 19.12.2024, 19/12/2024, 19-12-2024, 3.1.24, {s['date'][0]}, {s['date_weekday'][0]}; and 2024-12-19. The value is
# the ISO date. A year of two digits is 2000 to 2049 from 00 to 49 and 1950 to 1999 from 50 to 99.
#
# A range of dates is two of them, or one that names the year, or the month and the year, once for both:
# {s['range'][0]}, {s['range_months'][0]}, {s['range_days'][0]}. The value is its first and last day.

$flags: [ CASE_INSENSITIVE ]
# A range before a date: it starts as its first date does.
$find: [ 'DateRange', 'Date' ]

Date:
  $fields: {{ year: Year, month: Month, day: Day }}
  $value: '#{{year}}-#{{month}}-#{{day}}'

# 2024-12-19
Date::Iso:
  $fields: {{ year: 'Year::Full', month: 'Month::Numeric' }}
  $patterns: '#{{year}}-#{{month}}-#{{day}}'

# 19.12.2024, 3.1.24: the day first
Date::Dotted:
  $fields: {{ month: 'Month::Numeric' }}
  $patterns: '#{{day}}\\.#{{month}}\\.#{{year}}'

# 19/12/2024, 19-12-2024, 3/1/24: the day first
Date::Slashed:
  $fields: {{ month: 'Month::Numeric' }}
  $patterns: [ '#{{day}}/#{{month}}/#{{year}}', '#{{day}}-#{{month}}-#{{year}}' ]

# {s['date'][0]}, {s['date_weekday'][0]}
Date::DayMonth:
  $fields: {{ year: 'Year::Full', month: 'Month::Name' }}
  $patterns: {quote(single)}

DateRange: {{}}

# {s['range'][0]}
DateRange::Dates:
  $fields: {{ start: Date, end: Date }}
  $patterns: '(${{From}} )?#{{start}}${{Till}}#{{end}}'
  $value: {{ start: '#{{start}}', end: '#{{end}}' }}

# {s['range_months'][0]}: the year once for both days
DateRange::Months:
  $fields: {{ startMonth: 'Month::Name', startDay: Day, endMonth: 'Month::Name', endDay: Day, year: 'Year::Full' }}
  $patterns: {quote('(${From} )?' + both)}
  $value: {{ start: '#{{year}}-#{{startMonth}}-#{{startDay}}', end: '#{{year}}-#{{endMonth}}-#{{endDay}}' }}

# {s['range_days'][0]}: the month and the year once for both days
DateRange::Days:
  $fields: {{ month: 'Month::Name', startDay: Day, endDay: Day, year: 'Year::Full' }}
  $patterns: {quote('(${From} )?' + days)}
  $value: {{ start: '#{{year}}-#{{month}}-#{{startDay}}', end: '#{{year}}-#{{month}}-#{{endDay}}' }}

# What stands between the two ends of a range: a word or a dash.
Till: {quote(lang['till'] + '| ?[-–—] ?')}

# The word a range may start with.
From: {quote(lang['from'])}

Year: {{}}

Year::Full: '\\d{{4}}'

Year::Short:
  $fields: {{ digits: TwoDigits }}

Year::Short::Recent: {{ $patterns: '#{{digits:TwoDigits::Low}}', $value: '20#{{digits}}' }}

Year::Short::Past: {{ $patterns: '#{{digits:TwoDigits::High}}', $value: '19#{{digits}}' }}

TwoDigits: {{}}
TwoDigits::Low: '[0-4]\\d'
TwoDigits::High: '[5-9]\\d'

Day: {{}}
Day::Two: '0[1-9]|[12]\\d|3[01]'
Day::One: {{ $fields: {{ digit: Digit }}, $patterns: '#{{digit}}', $value: '0#{{digit}}' }}

Month: {{}}

Month::Numeric:
  $patterns: '0[1-9]|1[0-2]'

Month::Numeric::One: {{ $fields: {{ digit: Digit }}, $patterns: '#{{digit}}', $value: '0#{{digit}}' }}

Month::Name: {{}}
{months}

Digit: '[1-9]'

Weekday: {quote(lang['weekday'])}
'''


def case(name, text, output):
    return f"{name}:\n  input: {quote(text)}\n  output:\n" + ''.join(f'    - {line}\n' for line in output)


def tests(code, lang):
    s = lang['samples']
    amount = lambda value: repr(float(value)) if isinstance(value, float) else str(value)
    number = [
        case('grouped_with_fraction', s['number'][0], [f"!Number {amount(s['number'][1])}"]),
        case('fraction_without_groups', s['plain'][0], [f"!Number {amount(s['plain'][1])}"]),
        case('grouped', s['whole'][0], [f"!Number {amount(s['whole'][1])}"]),
        case('whole', '48', ['!Number 48']),
        case('fraction', '0,75', ['!Number 0.75']),
        "words_have_no_number:\n  input: 'A-B, C'\n  output: []\n",
    ]
    percent = [
        case('sign', s['percent'][0], [f"!Percent {amount(s['percent'][1])}"]),
        case('word', s['percent_word'][0], [f"!Percent {amount(s['percent_word'][1])}"]),
        case('minus', '-3%', ['!Percent -3']),
        "number_alone_is_no_percent:\n  input: '12,5'\n  output: []\n",
    ]
    pay = lambda kind, value, currency: f"!Money::{kind} {{ amount: {amount(value)}, currency: {quote(currency)} }}"
    rate = s['rate']
    moneys = [
        case('amount', s['money'][0], [pay('Amount', s['money'][1], s['money'][2])]),
        case('code_before', s['money_before'][0], [pay('Amount', s['money_before'][1], s['money_before'][2])]),
        case('currency_as_a_word', s['money_word'][0], [pay('Amount', s['money_word'][1], s['money_word'][2])]),
        case('minus', s['negative'][0], [pay('Negative', s['negative'][1], s['negative'][2])]),
        case('parentheses', f"({s['money'][0]})", [pay('Negative', -s['money'][1], s['money'][2])]),
        case('rate', rate[0], [f"!Money::Rate {{ amount: {amount(rate[1])}, currency: {quote(rate[2])}, per: {quote(rate[3])} }}"]),
        case('no_break_spaces', s['money'][0].replace(' ', '\u00a0'), [pay('Amount', s['money'][1], s['money'][2])]),
        "number_alone_is_no_money:\n  input: '1234,56'\n  output: []\n",
    ]
    rng = lambda kind, sample: f"!DateRange::{kind} {{ start: {quote(sample[1])}, end: {quote(sample[2])} }}"
    date = [
        case('iso', '2024-12-19', ["!Date::Iso '2024-12-19'"]),
        case('dotted', '19.12.2024', ["!Date::Dotted '2024-12-19'"]),
        case('slashed', '19/12/2024', ["!Date::Slashed '2024-12-19'"]),
        case('hyphened', '19-12-2024', ["!Date::Slashed '2024-12-19'"]),
        case('short_year_and_one_digit', '3.1.24', ["!Date::Dotted '2024-01-03'"]),
        case('short_year_of_the_last_century', '03/01/99', ["!Date::Slashed '1999-01-03'"]),
        case('month_name', s['date'][0], [f"!Date::DayMonth {quote(s['date'][1])}"]),
        case('month_name_with_weekday', s['date_weekday'][0], [f"!Date::DayMonth {quote(s['date_weekday'][1])}"]),
        case('month_name_short', s['date_short'][0], [f"!Date::DayMonth {quote(s['date_short'][1])}"]),
    ]
    # Every month by its first name, on the fifth day.
    for index, forms in enumerate(lang['months']):
        text = s['day'].format(d=5, m=forms[0])
        date.append(case(f'month_{index + 1:02}', text, [f"!Date::DayMonth '2024-{index + 1:02}-05'"]))
    date += [
        case('range_of_two_dates', s['range'][0], [rng('Dates', s['range'])]),
        case('range_with_one_year', s['range_months'][0], [rng('Months', s['range_months'])]),
        case('range_with_one_month_and_year', s['range_days'][0], [rng('Days', s['range_days'])]),
        "a_number_with_a_fraction_is_no_date:\n  input: '19,12'\n  output: []\n",
    ]
    return {
        'numbers': "$imports: 'numbers'\n\n" + '\n'.join(number),
        'percents': "$imports: 'percents'\n\n" + '\n'.join(percent),
        'money': "$imports: 'money'\n\n" + '\n'.join(moneys),
        'dates': "$imports: 'dates'\n\n" + '\n'.join(date),
    }


def main():
    for code, lang in LANGUAGES.items():
        folder = ROOT / f'common-{code}'
        folder.mkdir(exist_ok=True)
        manifest = {
            'name': f'texomy.common.{code}',
            'version': '1.0.0',
            'texomy': 1,
            'description': f"Numbers, percentages, amounts of money and calendar dates as {lang['language']} writes them: "
                           f"{lang['examples']}. The values are the same as those of texomy.common.en: the number, the "
                           f"amount with the ISO code of its currency, the ISO date.",
            'dependencies': {'common': COMMON},
        }
        (folder / 'texomy.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
        modules = {'numbers': numbers, 'percents': percents, 'money': money, 'dates': dates}
        cases = tests(code, lang)
        for name, write in modules.items():
            (folder / f'{name}.yml').write_text(write(code, lang))
            (folder / f'{name}.test.yml').write_text(cases[name])
        print(folder.name)


if __name__ == '__main__':
    main()

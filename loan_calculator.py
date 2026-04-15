import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, date

def add_a_month(x:date):
    """
    Функция принемает дату и возрращает дату на 30 дней впередь с учетом месяцев и високосного года
    :param x: дата
    :return: дата + месяц
    """
    day_in_month = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

    if ((x.year % 4 == 0) and (x.year % 100 != 0) or (x.year % 400 == 0)) and (x.month == 2):
        return x + timedelta(days=29)
    return x + timedelta(days=day_in_month[x.month])

if "is_not_first" not in st.session_state: # Проверка на первый запуск, что бы не прорисовывать не нужные данные
    st.session_state["is_not_first"] = False

if "press_button" not in st.session_state: # Проверка нажатие кнопки для понимания какое сообщение вывести
    st.session_state["press_button"] = False

st.write("# Кредитный калькулятор")

#!!! Проверка на ввод сделана через выбор соответствующих виджетов и их настройки
# Объекты для ввода данных для расчета

st.write("## Сумма кредита")
sum_credit = st.number_input(
    "Введите сумму кредита в рублях, минимальное значение 10 000, максимальное значение 5 000 000",
    min_value=10000,
    max_value=5000000,
    value=200000
)

st.write("## Процентная ставка")
credit_rate = st.slider("Процентная ставка", 1.0, 20.0, 12.0, 0.1)

st.write("## Срок кредита ")
loan_term = st.slider("Установите срок кредита в месяцах", 1, 60, 24, 1)

st.write("## Тип платежа")
payment_type = st.radio(
    "Выберите тип платежа", ["Дифференцированный график", "Аннуитетный график"], horizontal=True
)

date_first_payment = st.date_input("Введите дату первого платежа", format="DD/MM/YYYY")

is_pressed = st.button("Расчитать") #конопка для расчета

if is_pressed:
    st.success("Расчет произведен", icon=":material/thumb_up:")
    st.session_state["press_button"] = True

    data_payment = []
    monthly_payment = []
    remaining_debt = []
    percentage_part = []
    debt_portion = []
    remaining_debt_end = []
#Расчеты с формулами датафреймы для облегчения вывода
    if payment_type == "Аннуитетный график":
        p = credit_rate/100/12
        x = round(sum_credit * (p + p / ((1 + p ) ** loan_term -1 )), 2)
        for i in range(0, loan_term):
            if i == 0:
                data_payment.append(date_first_payment)
                remaining_debt.append(sum_credit)
            else:
                data_payment.append(add_a_month(data_payment[i - 1]))
                remaining_debt.append(remaining_debt_end[i - 1])
            monthly_payment.append(x)
            percentage_part.append(round(remaining_debt[i] * p, 2))
            debt_portion.append(monthly_payment[i] - percentage_part[i])
            remaining_debt_end.append(remaining_debt[i] - debt_portion[i])
            st.session_state.df = pd.DataFrame(
                {
                    "Дата платежа": data_payment,
                    "Остаток долга": remaining_debt,
                    "Платеж": monthly_payment,
                    "Процентная часть": percentage_part,
                    "Долговая часть": debt_portion,
                    "Долг на конец периода": remaining_debt_end,
                }
            )
            st.session_state["monthly payment"] = x
            st.session_state["total_loan_amount"] = st.session_state.df['Платеж'].sum()
            st.session_state["sum_credit"] = sum_credit
            st.session_state["is_not_first"] = True
    if payment_type == "Дифференцированный график":
        p = credit_rate / 100 / 12
        b = sum_credit / loan_term
        for i in range(0, loan_term):
            if i == 0:
                data_payment.append(date_first_payment)
                remaining_debt.append(sum_credit)
            else:
                data_payment.append(add_a_month(data_payment[i - 1]))
                remaining_debt.append(remaining_debt_end[i - 1])
            debt_portion.append(round(b, 2))
            percentage_part.append(round(remaining_debt[i] * p, 2))
            monthly_payment.append(percentage_part[i]+debt_portion[i])
            remaining_debt_end.append(remaining_debt[i] - debt_portion[i])

            st.session_state.df = pd.DataFrame(
                {
                    "Дата платежа": data_payment,
                    "Остаток долга": remaining_debt,
                    "Платеж": monthly_payment,
                    "Процентная часть": percentage_part,
                    "Долговая часть": debt_portion,
                    "Долг на конец периода": remaining_debt_end,
                }
            )
            st.session_state["monthly payment"] = 0
            st.session_state["total_loan_amount"] = st.session_state.df['Платеж'].sum()
            st.session_state["sum_credit"] = sum_credit
            st.session_state["is_not_first"] = True


if st.session_state["press_button"] == False: # Прикзнак на события связанное с изменением исходных данных
    st.error(""" Исходные данные  изменились, нажмите "Расчитать" что бы произвести расчет""")
st.session_state["press_button"] = False

if st.session_state["is_not_first"] == True: # Признак первого запуска, если впервые нечего не появляеться
    if st.session_state["monthly payment"] != 0: # Также расчеты остаются на экране до следующего расчета
        st.write('## Ежемесячный платеж', st.session_state["monthly payment"])
    st.write('## Общая сумма кредита', round(st.session_state["total_loan_amount"], 2))
    st.write('## Переплата', round(st.session_state["total_loan_amount"] - st.session_state["sum_credit"], 2))
    st.dataframe(st.session_state.df, hide_index=True, height="content")


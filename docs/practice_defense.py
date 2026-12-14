"""Run from the LendLink root with python -m docs.practice_defense."""

from datetime import date
import traceback

from app.services.loan_calculator import calculate_loan, generate_schedule


def predict(question, answer):
    print(f"\n{question}")
    input("Say your answer out loud, then press Enter to check. ")
    print(answer)


def diagnose(example, why, fix):
    print(f"\nTry to diagnose this example: {example.__doc__}")
    try:
        example()
    except (ValueError, KeyError, IndexError, NameError, TypeError):
        print(traceback.format_exc())
        predict("Read the last line. What failed and what would you change?", why)
        print("After the correction:", fix())
    else:
        print("No exception occurred. Check whether the underlying behavior changed.")


def main():
    print("LendLink practice | All amounts in pesos | No database writes")
    print('Open app/services/loan_calculator.py. Look for def calculate_loan.')
    print('We call calculate_loan("1000", "2", 3).')
    result = calculate_loan("1000", "2", 3)
    predict("What does each input mean?",
            "1000 is the amount borrowed. 2 means 2 percent each month. 3 is the number of months.")
    predict("Line 86 divides the rate by 100. What is the total interest?",
            f'1000 x (2 / 100) x 3 = {result["total_interest"]}')
    predict("Line 89 adds the principal and interest. What is due in total?",
            f'1000 + {result["total_interest"]} = {result["total_repayment"]}')
    predict("At return on line 114, which names can we look up?",
            ", ".join(result.keys()))
    predict("Why a dictionary here?",
            'Each result has a name. result["total_interest"] asks for interest directly.')

    print("\nOpen generate_schedule on line 125. The first due date is January 31, 2027.")
    schedule = generate_schedule("1000", "2", 3, date(2027, 1, 31))
    predict("Line 160 uses range(1, 3 + 1). Which numbers does the loop visit?",
            "1, 2 and 3. Python stops before 4.")
    for row in schedule:
        number = row["installment_number"]
        final = number == result["term_months"]
        predict(f"Pass {number}. Is {number} == 3 true? Which amount does line 163 select?",
                f'{final}. The {"final" if final else "regular"} amount is {row["amount_due"]}. '
                f'The due date is {row["due_date"]}.')
    total = sum(row["amount_due"] for row in schedule)
    predict("Why is the last payment different?",
            f'The first two leave {schedule[-1]["amount_due"]}. All three add up to {total}.')
    predict("Why a list of dictionaries?",
            'The list keeps the months in order. Each dictionary names the values for one month. '
            'schedule[0]["amount_due"] means the amount for the first month.')

    print("\nDebugging lab. The following errors are intentional and caught here.")
    print("Find the error name, then the file and expression just above it.")

    def wrong_key():
        """result["interest"]"""
        return result["interest"]

    def wrong_index():
        """schedule[3]"""
        return schedule[3]

    def wrong_type():
        """3 + "1" """
        return 3 + "1"

    def wrong_scope():
        """Read the calculator's local variable total_interest outside the function."""
        return total_interest  # noqa: F821 - intentional scope exercise

    def zero_months():
        """calculate_loan("1000", "2", 0)"""
        return calculate_loan("1000", "2", 0)

    diagnose(wrong_key, 'KeyError. Check result.keys(). Use "total_interest".',
             lambda: result["total_interest"])
    diagnose(wrong_index, "IndexError. The three positions are 0, 1 and 2. Use 2 for the third.",
             lambda: schedule[2]["amount_due"])
    diagnose(wrong_type, 'TypeError. "1" is text. Convert valid numeric text before adding.',
             lambda: 3 + int("1"))
    diagnose(wrong_scope, 'NameError. The calculator returns its local value in result. '
             'Use result["total_interest"] in the caller.', lambda: result["total_interest"])
    diagnose(zero_months, "ValueError. The guard on line 75 rejects zero before division. "
             "Correct the input and keep the guard.", lambda: calculate_loan("1000", "2", 3)["total_interest"])
    wrong = calculate_loan("1000", "0.02", 3)
    predict(f'No exception, but interest is {wrong["total_interest"]}. Why?',
            'We passed 0.02 percent instead of 2 percent. The function already divides by 100. '
            f'Passing "2" returns {result["total_interest"]}.')
    print("\nFinal challenge: close these answers and explain the calculation, loop and one bug to a teammate.")


if __name__ == "__main__":
    main()

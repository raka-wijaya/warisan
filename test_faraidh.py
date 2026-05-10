from kalkulator_waris import FaraidhCalculator
from fractions import Fraction
import sys

def test_case_1():
    # Deceased: Male, Estate: 120M
    # Heirs: Wife, 1 Son, 1 Daughter
    # Expect: Wife (1/8 = 15M), Son (Asabah 7/8 * 2/3 = 7/12 = 70M), Daughter (Asabah 7/8 * 1/3 = 7/24 = 35M)
    heirs = {'istri': 1, 'anak_lk': 1, 'anak_pr': 1}
    calc = FaraidhCalculator(120_000_000, 'L', heirs)
    calc.calculate()
    
    assert calc.shares['istri'] == Fraction(1, 8)
    assert calc.shares['anak_lk'] == Fraction(7, 12)
    assert calc.shares['anak_pr'] == Fraction(7, 24)
    print("Test Case 1 passed!")

def test_case_2_aul():
    # Heirs: Husband, 2 Full Sisters
    # Shares: Husband (1/2), 2 Sisters (2/3)
    # Total: 1/2 + 2/3 = 3/6 + 4/6 = 7/6
    # After Aul: Husband (3/7), Sisters (4/7)
    heirs = {'suami': 1, 'saudara_pr_kandung': 2}
    calc = FaraidhCalculator(100, 'P', heirs)
    calc.calculate()
    
    if calc.shares['suami'] != Fraction(3, 7) or calc.shares['saudara_pr_kandung'] != Fraction(4, 7):
        print(f"DEBUG AUL: suami={calc.shares['suami']}, sisters={calc.shares['saudara_pr_kandung']}")
    assert calc.shares['suami'] == Fraction(3, 7)
    assert calc.shares['saudara_pr_kandung'] == Fraction(4, 7)
    print("Test Case 2 (Aul) passed!")

def test_case_3_radd():
    # Heirs: Mother, 1 Daughter
    # Shares: Mother (1/6), Daughter (1/2 = 3/6)
    # Total: 4/6 = 2/3. No Asabah.
    # Radd: Total shares adjusted to 1. 
    # Ratio Mother:Daughter = 1/6 : 3/6 = 1 : 3.
    # New Shares: Mother (1/4), Daughter (3/4)
    heirs = {'ibu': 1, 'anak_pr': 1}
    calc = FaraidhCalculator(100, 'L', heirs)
    calc.calculate()
    
    assert calc.shares['ibu'] == Fraction(1, 4)
    assert calc.shares['anak_pr'] == Fraction(3, 4)
    print("Test Case 3 (Radd) passed!")

if __name__ == "__main__":
    try:
        test_case_1()
        test_case_2_aul()
        test_case_3_radd()
        print("\nAll tests passed successfully!")
    except AssertionError as e:
        print(f"Test failed!")
        sys.exit(1)

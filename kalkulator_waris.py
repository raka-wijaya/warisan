import sys
from fractions import Fraction

class FaraidhCalculator:
    def __init__(self, estate_value, gender, heirs):
        self.estate_value = estate_value
        self.gender = gender # 'L' for Male, 'P' for Female
        self.heirs = heirs # Dictionary of {relationship: count}
        self.shares = {} # Final shares in Fraction
        self.results = {} # Final amount
        
    def calculate(self):
        # 1. Total denominator tracking
        total_share = Fraction(0)
        potential_shares = {}
        
        # Helper: check existence
        has_son = self.heirs.get('anak_lk', 0) > 0
        has_daughter = self.heirs.get('anak_pr', 0) > 0
        has_grandson = self.heirs.get('cucu_lk', 0) > 0
        has_granddaughter = self.heirs.get('cucu_pr', 0) > 0
        has_descendants = has_son or has_daughter or has_grandson or has_granddaughter
        
        has_father = self.heirs.get('ayah', 0) > 0
        
        has_multiple_siblings = (
            self.heirs.get('saudara_lk_kandung', 0) + 
            self.heirs.get('saudara_pr_kandung', 0) + 
            self.heirs.get('saudara_lk_seayah', 0) + 
            self.heirs.get('saudara_pr_seayah', 0) + 
            self.heirs.get('saudara_seibu', 0)
        ) > 1

        # 2. Ashabul Furud (Fixed Shares)
        
        # Husband / Wife
        if self.gender == 'P': # Deceased is female
            if self.heirs.get('suami', 0) > 0:
                potential_shares['suami'] = Fraction(1, 4) if has_descendants else Fraction(1, 2)
        else: # Deceased is male
            if self.heirs.get('istri', 0) > 0:
                potential_shares['istri'] = Fraction(1, 8) if has_descendants else Fraction(1, 4)

        # Father
        if has_father:
            if has_son or has_grandson:
                potential_shares['ayah'] = Fraction(1, 6)
            elif has_daughter or has_granddaughter:
                # Father gets 1/6 PLUS Asabah (handled later)
                potential_shares['ayah'] = Fraction(1, 6)

        # Mother
        if self.heirs.get('ibu', 0) > 0:
            if has_descendants or has_multiple_siblings:
                potential_shares['ibu'] = Fraction(1, 6)
            else:
                # Handle Umariyatain (Gharrawain)
                is_gharrawain = False
                spouse_key = 'suami' if 'suami' in potential_shares else ('istri' if 'istri' in potential_shares else None)
                if spouse_key and has_father and sum(self.heirs.values()) == (self.heirs.get(spouse_key) + 2): # Spouse + Ayah + Ibu
                    is_gharrawain = True
                
                if is_gharrawain:
                    spouse_share = potential_shares[spouse_key]
                    potential_shares['ibu'] = (Fraction(1) - spouse_share) * Fraction(1, 3)
                else:
                    potential_shares['ibu'] = Fraction(1, 3)

        # Daughters
        if not has_son:
            count = self.heirs.get('anak_pr', 0)
            if count == 1:
                potential_shares['anak_pr'] = Fraction(1, 2)
            elif count > 1:
                potential_shares['anak_pr'] = Fraction(2, 3)

        # Granddaughters (if no children/sons)
        if not (has_son or has_daughter or has_grandson):
            count = self.heirs.get('cucu_pr', 0)
            if count == 1:
                potential_shares['cucu_pr'] = Fraction(1, 2)
            elif count > 1:
                potential_shares['cucu_pr'] = Fraction(2, 3)
        elif has_daughter == 1 and not has_son and not has_grandson:
            # Completing 2/3
            potential_shares['cucu_pr'] = Fraction(1, 6)

        # Siblings seibu
        if not (has_father or has_descendants):
            count = self.heirs.get('saudara_seibu', 0)
            if count == 1:
                potential_shares['saudara_seibu'] = Fraction(1, 6)
            elif count > 1:
                potential_shares['saudara_seibu'] = Fraction(1, 3)

        # Sisters kandung (if no father, no descendants, no brothers kandung)
        if not (has_father or has_son or has_grandson or self.heirs.get('saudara_lk_kandung', 0) > 0):
            count = self.heirs.get('saudara_pr_kandung', 0)
            if count == 1 and not has_daughter:
                potential_shares['saudara_pr_kandung'] = Fraction(1, 2)
            elif count > 1 and not has_daughter:
                potential_shares['saudara_pr_kandung'] = Fraction(2, 3)

        # 3. Asabah (Residury) logic
        total_fixed = sum(potential_shares.values())
        remaining = Fraction(1) - total_fixed
        asabah_found = False
        asabah_shares = {}

        # Exclusion & Priority Logic for Asabah
        if has_son:
            asabah_found = True
            sons = self.heirs.get('anak_lk', 0)
            daughters = self.heirs.get('anak_pr', 0)
            total_parts = (sons * 2) + daughters
            share_per = remaining / total_parts
            if sons: asabah_shares['anak_lk'] = share_per * 2 * sons
            if daughters: asabah_shares['anak_pr'] = share_per * daughters
        elif has_grandson:
            asabah_found = True
            gsons = self.heirs.get('cucu_lk', 0)
            gdaughters = self.heirs.get('cucu_pr', 0) # Simplification: ignores deeper granddaughters if grandson exists
            total_parts = (gsons * 2) + gdaughters
            share_per = remaining / total_parts
            if gsons: asabah_shares['cucu_lk'] = share_per * 2 * gsons
            if gdaughters: asabah_shares['cucu_pr'] = share_per * gdaughters
        elif has_father:
            asabah_found = True
            potential_shares['ayah'] = potential_shares.get('ayah', Fraction(0)) + remaining
        elif self.heirs.get('saudara_lk_kandung', 0) > 0 or self.heirs.get('saudara_pr_kandung', 0) > 0:
            asabah_found = True
            bro = self.heirs.get('saudara_lk_kandung', 0)
            sis = self.heirs.get('saudara_pr_kandung', 0)
            total_parts = (bro * 2) + sis
            share_per = remaining / total_parts
            if bro: asabah_shares['saudara_lk_kandung'] = share_per * 2 * bro
            if sis: asabah_shares['saudara_pr_kandung'] = share_per * sis

        final_total = sum(potential_shares.values()) + sum(asabah_shares.values())
        
        # Case: Aul (Total > 1)
        if final_total > 1:
            # Scale everything down
            for k in potential_shares:
                potential_shares[k] = potential_shares[k] / final_total
            # Asabah would be 0 in Aul cases normally
            for k in asabah_shares:
                asabah_shares[k] = asabah_shares[k] / final_total
        
        # Case: Radd (Total < 1 and No Asabah)
        elif final_total < 1 and not asabah_found:
            # Spouse does not receive Radd normally
            spouse_key = 'suami' if 'suami' in potential_shares else ('istri' if 'istri' in potential_shares else None)
            spouse_share = potential_shares.get(spouse_key, Fraction(0))
            
            non_spouse_total = final_total - spouse_share
            if non_spouse_total > 0:
                multiplier = (Fraction(1) - spouse_share) / non_spouse_total
                for k in potential_shares:
                    if k != spouse_key:
                        potential_shares[k] *= multiplier
            else:
                # Only spouse left? (Unlikely in standard radd but safety)
                if spouse_key:
                    potential_shares[spouse_key] = Fraction(1)

        # Merge results
        for k, v in potential_shares.items():
            self.shares[k] = v
        for k, v in asabah_shares.items():
            self.shares[k] = self.shares.get(k, 0) + v
            
        # Calculate money
        for k, v in self.shares.items():
            count = self.heirs.get(k, 1)
            total_for_group = float(v) * self.estate_value
            self.results[k] = {
                'total_group': total_for_group,
                'per_person': total_for_group / count if count > 0 else 0,
                'fraction': str(v)
            }

def main():
    print("="*50)
    print("   KALKULATOR WARIS ISLAM (FARAIDH) LENGKAP")
    print("="*50)
    
    try:
        estate = float(input("Masukkan total nilai harta (angka saja, misal 100000000): "))
        gender = input("Jenis kelamin jenazah (L/P): ").upper()
        
        heirs = {}
        print("\n--- Input Ahli Waris (isi 0 jika tidak ada) ---")
        
        if gender == 'L':
            heirs['istri'] = int(input("Jumlah Istri: "))
        else:
            heirs['suami'] = int(input("Suami (1/0): "))
            
        heirs['ayah'] = int(input("Ayah (1/0): "))
        heirs['ibu'] = int(input("Ibu (1/0): "))
        heirs['anak_lk'] = int(input("Anak Laki-laki: "))
        heirs['anak_pr'] = int(input("Anak Perempuan: "))
        heirs['cucu_lk'] = int(input("Cucu Laki-laki (dari anak lk): "))
        heirs['cucu_pr'] = int(input("Cucu Perempuan (dari anak lk): "))
        heirs['saudara_lk_kandung'] = int(input("Saudara Laki-laki Kandung: "))
        heirs['saudara_pr_kandung'] = int(input("Saudara Perempuan Kandung: "))
        heirs['saudara_seibu'] = int(input("Saudara Seibu (lk/pr): "))
        
        calc = FaraidhCalculator(estate, gender, heirs)
        calc.calculate()
        
        print("\n" + "="*50)
        print("                HASIL PERHITUNGAN")
        print("="*50)
        
        labels = {
            'suami': 'Suami',
            'istri': 'Istri',
            'ayah': 'Ayah',
            'ibu': 'Ibu',
            'anak_lk': 'Anak Laki-laki',
            'anak_pr': 'Anak Perempuan',
            'cucu_lk': 'Cucu Laki-laki',
            'cucu_pr': 'Cucu Perempuan',
            'saudara_lk_kandung': 'Saudara Laki-laki Kandung',
            'saudara_pr_kandung': 'Saudara Perempuan Kandung',
            'saudara_seibu': 'Saudara Seibu'
        }
        
        for key, data in calc.results.items():
            count = heirs.get(key, 0)
            if count > 0:
                print(f"{labels.get(key, key)}:")
                print(f"  Bagian: {data['fraction']}")
                print(f"  Total Kelompok: Rp {data['total_group']:,.2f}")
                if count > 1:
                    print(f"  Per Orang: Rp {data['per_person']:,.2f}")
        
        total_calc = sum(d['total_group'] for d in calc.results.values())
        print("-" * 40)
        print(f"Total Harta Terbagi: Rp {total_calc:,.2f}")
        
    except ValueError as e:
        print(f"Error: Input harus berupa angka. {e}")
    except Exception as e:
        print(f"Terjadi kesalahan: {e}")

if __name__ == "__main__":
    main()

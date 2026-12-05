# Error Analysis — `expA_full_flash_lite_v2_dev` (dev)

Total contract-category errors: **154**

## Error Type Distribution

| Error Type | Count | Share |
|---|---:|---:|
| `partial_span_mismatch` | 59 | 38.3% |
| `missed_clause` | 42 | 27.3% |
| `false_positive_on_absent` | 34 | 22.1% |
| `hallucinated_quote` | 11 | 7.1% |
| `wrong_span_low_overlap` | 8 | 5.2% |

## Top 20 Worst Cases for Manual Review

### 1. `VARIABLESEPARATEACCOUNT_04_30_2014-EX-13.C-UNCONDITIONAL CAPITAL MAINTENANCE AGREEMENT` — **Termination For Convenience** (`hallucinated_quote`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** AIG shall have the absolute right to terminate this Agreement upon thirty (30) days' prior written notice to the Company, which notice shall state the effective date of termination (the "Termination Date"); provided, how

### 2. `BONTONSTORESINC_04_20_2018-EX-99.3-AGENCY AGREEMENT` — **Termination For Convenience** (`hallucinated_quote`)
- Best Jaccard: `0.1406` (tp=0, fp=1, fn=1)
- **Gold:** Subject to the Wind-Down Budget and payment of Expenses, Agent shall use the E-Commerce Platform in connection with the GOB Sale to fulfill customer orders made during the GOB Sale Term and otherwise promote the GOB Sale
- **Pred:** Agent may, in its discretion, earlier terminate the GOB Sale on a Store-by-Store basis upon not less than seven (7) days' prior written notice (a "Vacate Notice") to Merchant (the "Vacate Date")

### 3. `SoupmanInc_20150814_8-K_EX-10.1_9230148_EX-10.1_Franchise Agreement1` — **Renewal Term** (`hallucinated_quote`)
- Best Jaccard: `0.2500` (tp=0, fp=1, fn=1)
- **Gold:** You shall have the option to renew the term of this Agreement, on the terms and conditions set forth in this Agreement, for four (4) additional ten (10) year terms, upon written notice given by you to us not less than si
- **Pred:** You shall have the option to renew the term of this Agreement, on the terms and conditions set forth in this Agreement, for four (4) additional ten (10) year terms, upon written notice given by you to us not less than si

### 4. `SoupmanInc_20150814_8-K_EX-10.1_9230148_EX-10.1_Franchise Agreement1` — **Non-Compete** (`hallucinated_quote`)
- Best Jaccard: `0.7273` (tp=1, fp=0, fn=1)
- **Gold:** In consideration for such training, trade secrets and confidential information, you and your principals agree that during the term of this Agreement, and for a continuous uninterrupted period commencing upon expiration o | 7.1.3 Own, maintain, operate, engage in, or have any interest in any business which is the same as or similar to the Franchised Business, or any other business which performs any type of child tutoring services, anywhere
- **Pred:** In consideration for such training, trade secrets and confidential information, you and your principals agree that during the term of this Agreement, and for a continuous uninterrupted period commencing upon expiration o

### 5. `AimmuneTherapeuticsInc_20200205_8-K_EX-10.3_11967170_EX-10.3_Development Agreement` — **Non-Compete** (`hallucinated_quote`)
- Best Jaccard: `0.8235` (tp=1, fp=0, fn=2)
- **Gold:** Aimmune covenants that it will not research or develop (including Develop) the Antibody itself, including not developing any modification, variant, fragment, progeny or derivatives of such Antibody, in each case, in a wa | Aimmune hereby covenants and agrees that it shall not (and shall cause the other Aimmune Agreement Entities not to), either directly or indirectly, 14  Source: AIMMUNE THERAPEUTICS, INC., 8-K, 2/5/2020      Develop, Manu | . Furthermore, Xencor hereby covenants and agrees that it shall not (and shall cause its Affiliates not to), either directly or through granting a license or other right to, or otherwise facilitating, a Third Party to (a
- **Pred:** Aimmune hereby covenants and agrees that it shall not (and shall cause the other Aimmune Agreement Entities not to), either directly or indirectly, Develop, Manufacture, or Commercialize the Product for use outside the L

### 6. `CURAEGISTECHNOLOGIES,INC_05_26_2010-EX-1-CORPORATE SPONSORSHIP AGREEMENT` — **Anti-Assignment** (`hallucinated_quote`)
- Best Jaccard: `0.8333` (tp=1, fp=0, fn=2)
- **Gold:** Any attempt to assign without the other party's consent will be null and void and will afford the non-assigning  party the right to immediately cancel and terminate this Agreement. | not be unreasonably withheld. | Neither party may assign its rights or powers under this Agreement without the express written consent of the other, which consent shall
- **Pred:** Neither party may assign its rights or powers under this Agreement without the express written consent of the other, which consent shall not be unreasonably withheld.

### 7. `RaeSystemsInc_20001114_10-Q_EX-10.57_2631790_EX-10.57_Co-Branding Agreement` — **Governing Law** (`hallucinated_quote`)
- Best Jaccard: `0.8571` (tp=1, fp=0, fn=1)
- **Gold:** This Agreement and any action | related  thereto  shall  be governed, controlled, interpreted and defined by and under  the laws of the State of California and the United States, without regard to  the conflicts of laws provisions thereof.
- **Pred:** This Agreement and any action related thereto shall be governed, controlled, interpreted and defined by and under the laws of the State of California and the United States, without regard to the conflicts of laws provisi

### 8. `INGEVITYCORP_05_16_2016-EX-10.5-INTELLECTUAL PROPERTY AGREEMENT` — **Termination For Convenience** (`hallucinated_quote`)
- Best Jaccard: `0.8621` (tp=1, fp=0, fn=1)
- **Gold:** any other Person, including SpinCo. | This Agreement may be terminated at any time prior to the Effective Time by Parent, in its sole and absolute discretion, without the approval or consent of
- **Pred:** This Agreement may be terminated at any time prior to the Effective Time by Parent, in its sole and absolute discretion, without the approval or consent of any other Person, including SpinCo.

### 9. `RaeSystemsInc_20001114_10-Q_EX-10.57_2631790_EX-10.57_Co-Branding Agreement` — **Renewal Term** (`hallucinated_quote`)
- Best Jaccard: `0.8621` (tp=1, fp=0, fn=1)
- **Gold:** Effective Date and shall remain in force for a period of one (1) year, and shall be automatically renewed for successive periods of one (1) year unless otherwise terminated  as provided  herein. | This  Agreement  shall  be effective upon the
- **Pred:** This Agreement shall be effective upon the Effective Date and shall remain in force for a period of one (1) year, and shall be automatically renewed for successive periods of one (1) year unless otherwise terminated as p

### 10. `ENTRUSTINC_07_24_1998-EX-10.5-STRATEGIC ALLIANCE AGREEMENT` — **Cap On Liability** (`hallucinated_quote`)
- Best Jaccard: `1.0000` (tp=1, fp=0, fn=5)
- **Gold:** Except for breach of Article                -------------------------------                               VIII and for Article XII, in no event shall either Party be liable to the other Party for any indirect, incidental | In no event shall either Party be liable for any special or punitive damages arising from breach of this Agreement. | For any cause of action arising under this                ---------------                                             Agreement, Nortel's liability to Entrust, and Entrust's liability to Nortel shall not exceed U.S.$5,00 | ETI's liability to Nortel arising from or relating to the intellectual     property indemnity set forth in the Enterprise License shall not exceed 50%     (fifty percent) of the monies paid by Nortel thereunder to a maxi | Notwithstanding the foregoing, each of Nortel's and Entrust's liability to the other Party for breach of Article II shall not exceed U.S.$10,000,000. | Notwithstanding any provision of the Source Code              -----------------                                                  License, ETI shall not be required to honour any product warranty or intellectual property 
- **Pred:** For any cause of action arising under this Agreement, Nortel's liability to Entrust, and Entrust's liability to Nortel shall not exceed U.S.$5,000,000.

### 11. `RaeSystemsInc_20001114_10-Q_EX-10.57_2631790_EX-10.57_Co-Branding Agreement` — **Termination For Convenience** (`hallucinated_quote`)
- Best Jaccard: `1.0000` (tp=2, fp=0, fn=1)
- **Gold:** NETTAXI  may terminate this Agreement at any time for | SpinRecords.com may terminate  this  Agreement  for no reason or for any reason upon sixty (60) days prior  written  notice  to  NETTAXI. | its  convenience,  for  no  reason or for any reason, upon sixty (60) days prior written  notice  to  SpinRecords.com.
- **Pred:** NETTAXI may terminate this Agreement at any time for its convenience, for no reason or for any reason, upon sixty (60) days prior written notice to SpinRecords.com. | SpinRecords.com may terminate this Agreement for no reason or for any reason upon sixty (60) days prior written notice to NETTAXI.

### 12. `ADUROBIOTECH,INC_06_02_2020-EX-10.7-CONSULTING AGREEMENT` — **Anti-Assignment** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** This Agreement shall not be assignable by Consultant.

### 13. `AimmuneTherapeuticsInc_20200205_8-K_EX-10.3_11967170_EX-10.3_Development Agreement` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Neither Party may assign or transfer this Agreement or any rights or obligations hereunder without the prior written consent of the other Party, except that a Party may make such an assignment or transfer without the oth

### 14. `ArcaUsTreasuryFund_20200207_N-2_EX-99.K5_11971930_EX-99.K5_Development Agreement` — **Termination For Convenience** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** This Agreement may be terminated at any time, without the payment of any penalty, upon 60 days' written notice, by the vote of a majority of the outstanding voting securities of the Fund or by the vote of the Fund's Trus

### 15. `ArcaUsTreasuryFund_20200207_N-2_EX-99.K5_11971930_EX-99.K5_Development Agreement` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** The services of the Blockchain Administrator to the Fund are not to be deemed to be exclusive, and the Blockchain Administrator and its affiliates are free to render services to others.

### 16. `ArcaUsTreasuryFund_20200207_N-2_EX-99.K5_11971930_EX-99.K5_Development Agreement` — **Uncapped Liability** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Notwithstanding the preceding sentence of this Section 5 to the contrary, nothing contained herein shall protect or be deemed to protect the Indemnified Parties against or entitle or be deemed to entitle the Indemnified 

### 17. `ArtaraTherapeuticsInc_20200110_8-K_EX-10.5_11943350_EX-10.5_License Agreement` — **Uncapped Liability** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** The specified minimum coverages and other provisions of this Article Seven do not constitute a limitation on ArTara's obligation to indemnify the University Indemnitees under this Agreement.

### 18. `BICYCLETHERAPEUTICSPLC_03_10_2020-EX-10.11-SERVICE AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** You shall faithfully and diligently perform such duties as you are required to undertake from time to time and exclusively devote the whole of your working time, skills, ability and attention to the business of the Compa

### 19. `BICYCLETHERAPEUTICSPLC_03_10_2020-EX-10.11-SERVICE AGREEMENT` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Change in Control: means and includes each of the following: (a) a Sale; or (b) a Takeover.

### 20. `BONTONSTORESINC_04_20_2018-EX-99.3-AGENCY AGREEMENT` — **Expiration Date** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** the GOB Sale shall commence at each Store on a date determined by Agent in its sole discretion after the occurrence of the Closing (the "Sale Commencement Date") and shall end at each Store no later than August 31, 2018 

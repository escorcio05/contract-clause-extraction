# Error Analysis — `expB_full_gemini35flash_v2_dev` (dev)

Total contract-category errors: **138**

## Error Type Distribution

| Error Type | Count | Share |
|---|---:|---:|
| `partial_span_mismatch` | 63 | 45.7% |
| `false_positive_on_absent` | 36 | 26.1% |
| `missed_clause` | 27 | 19.6% |
| `hallucinated_quote` | 7 | 5.1% |
| `wrong_span_low_overlap` | 5 | 3.6% |

## Top 20 Worst Cases for Manual Review

### 1. `ENTRUSTINC_07_24_1998-EX-10.5-STRATEGIC ALLIANCE AGREEMENT` — **Change Of Control** (`hallucinated_quote`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Entrust shall be entitled to the benefit of the NTL intellectual property licenses specified in Exhibit A (the "NTL Technology") for so long as NTL effectively owns or controls more than fifty percent (50%) of the voting

### 2. `CURAEGISTECHNOLOGIES,INC_05_26_2010-EX-1-CORPORATE SPONSORSHIP AGREEMENT` — **Anti-Assignment** (`hallucinated_quote`)
- Best Jaccard: `0.8333` (tp=1, fp=0, fn=2)
- **Gold:** Any attempt to assign without the other party's consent will be null and void and will afford the non-assigning  party the right to immediately cancel and terminate this Agreement. | not be unreasonably withheld. | Neither party may assign its rights or powers under this Agreement without the express written consent of the other, which consent shall
- **Pred:** Neither party may assign its rights or powers under this Agreement without the express written consent of the other, which consent shall not be unreasonably withheld.

### 3. `RaeSystemsInc_20001114_10-Q_EX-10.57_2631790_EX-10.57_Co-Branding Agreement` — **Governing Law** (`hallucinated_quote`)
- Best Jaccard: `0.8571` (tp=1, fp=0, fn=1)
- **Gold:** This Agreement and any action | related  thereto  shall  be governed, controlled, interpreted and defined by and under  the laws of the State of California and the United States, without regard to  the conflicts of laws provisions thereof.
- **Pred:** This Agreement and any action related thereto shall be governed, controlled, interpreted and defined by and under the laws of the State of California and the United States, without regard to the conflicts of laws provisi

### 4. `INGEVITYCORP_05_16_2016-EX-10.5-INTELLECTUAL PROPERTY AGREEMENT` — **Termination For Convenience** (`hallucinated_quote`)
- Best Jaccard: `0.8621` (tp=1, fp=0, fn=1)
- **Gold:** any other Person, including SpinCo. | This Agreement may be terminated at any time prior to the Effective Time by Parent, in its sole and absolute discretion, without the approval or consent of
- **Pred:** This Agreement may be terminated at any time prior to the Effective Time by Parent, in its sole and absolute discretion, without the approval or consent of any other Person, including SpinCo.

### 5. `AimmuneTherapeuticsInc_20200205_8-K_EX-10.3_11967170_EX-10.3_Development Agreement` — **Non-Compete** (`hallucinated_quote`)
- Best Jaccard: `0.9444` (tp=1, fp=0, fn=2)
- **Gold:** Aimmune covenants that it will not research or develop (including Develop) the Antibody itself, including not developing any modification, variant, fragment, progeny or derivatives of such Antibody, in each case, in a wa | Aimmune hereby covenants and agrees that it shall not (and shall cause the other Aimmune Agreement Entities not to), either directly or indirectly, 14  Source: AIMMUNE THERAPEUTICS, INC., 8-K, 2/5/2020      Develop, Manu | . Furthermore, Xencor hereby covenants and agrees that it shall not (and shall cause its Affiliates not to), either directly or through granting a license or other right to, or otherwise facilitating, a Third Party to (a
- **Pred:** Furthermore, Xencor hereby covenants and agrees that it shall not (and shall cause its Affiliates not to), either directly or through granting a license or other right to, or otherwise facilitating, a Third Party to (a) 

### 6. `ENTRUSTINC_07_24_1998-EX-10.5-STRATEGIC ALLIANCE AGREEMENT` — **Cap On Liability** (`hallucinated_quote`)
- Best Jaccard: `1.0000` (tp=1, fp=0, fn=5)
- **Gold:** Except for breach of Article                -------------------------------                               VIII and for Article XII, in no event shall either Party be liable to the other Party for any indirect, incidental | In no event shall either Party be liable for any special or punitive damages arising from breach of this Agreement. | For any cause of action arising under this                ---------------                                             Agreement, Nortel's liability to Entrust, and Entrust's liability to Nortel shall not exceed U.S.$5,00 | ETI's liability to Nortel arising from or relating to the intellectual     property indemnity set forth in the Enterprise License shall not exceed 50%     (fifty percent) of the monies paid by Nortel thereunder to a maxi | Notwithstanding the foregoing, each of Nortel's and Entrust's liability to the other Party for breach of Article II shall not exceed U.S.$10,000,000. | Notwithstanding any provision of the Source Code              -----------------                                                  License, ETI shall not be required to honour any product warranty or intellectual property 
- **Pred:** For any cause of action arising under this Agreement, Nortel's liability to Entrust, and Entrust's liability to Nortel shall not exceed U.S.$5,000,000.

### 7. `RaeSystemsInc_20001114_10-Q_EX-10.57_2631790_EX-10.57_Co-Branding Agreement` — **Termination For Convenience** (`hallucinated_quote`)
- Best Jaccard: `1.0000` (tp=2, fp=0, fn=1)
- **Gold:** NETTAXI  may terminate this Agreement at any time for | SpinRecords.com may terminate  this  Agreement  for no reason or for any reason upon sixty (60) days prior  written  notice  to  NETTAXI. | its  convenience,  for  no  reason or for any reason, upon sixty (60) days prior written  notice  to  SpinRecords.com.
- **Pred:** NETTAXI may terminate this Agreement at any time for its convenience, for no reason or for any reason, upon sixty (60) days prior written notice to SpinRecords.com. | SpinRecords.com may terminate this Agreement for no reason or for any reason upon sixty (60) days prior written notice to NETTAXI.

### 8. `ADUROBIOTECH,INC_06_02_2020-EX-10.7-CONSULTING AGREEMENT` — **Anti-Assignment** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** This Agreement shall not be assignable by Consultant.

### 9. `ADUROBIOTECH,INC_06_02_2020-EX-10.7-CONSULTING AGREEMENT` — **Renewal Term** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** This Agreement may be extended upon mutual written agreement of the parties.

### 10. `AimmuneTherapeuticsInc_20200205_8-K_EX-10.3_11967170_EX-10.3_Development Agreement` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Neither Party may assign or transfer this Agreement or any rights or obligations hereunder without the prior written consent of the other Party, except that a Party may make such an assignment or transfer without the oth

### 11. `ArcaUsTreasuryFund_20200207_N-2_EX-99.K5_11971930_EX-99.K5_Development Agreement` — **Termination For Convenience** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** This Agreement may be terminated at any time, without the payment of any penalty, upon 60 days' written notice, by the vote of a majority of the outstanding voting securities of the Fund or by the vote of the Fund's Trus

### 12. `ArcaUsTreasuryFund_20200207_N-2_EX-99.K5_11971930_EX-99.K5_Development Agreement` — **Uncapped Liability** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Notwithstanding the preceding sentence of this Section 5 to the contrary, nothing contained herein shall protect or be deemed to protect the Indemnified Parties against or entitle or be deemed to entitle the Indemnified 

### 13. `BICYCLETHERAPEUTICSPLC_03_10_2020-EX-10.11-SERVICE AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** You shall faithfully and diligently perform such duties as you are required to undertake from time to time and exclusively devote the whole of your working time, skills, ability and attention to the business of the Compa

### 14. `BICYCLETHERAPEUTICSPLC_03_10_2020-EX-10.11-SERVICE AGREEMENT` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** The provisions of this paragraph 11.8 shall apply in lieu of, and expressly supersede, the provisions of paragraph 11.7 regarding severance pay and benefits upon a termination by the Company without Cause or by you for G

### 15. `BONTONSTORESINC_04_20_2018-EX-99.3-AGENCY AGREEMENT` — **Expiration Date** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** the GOB Sale shall commence at each Store on a date determined by Agent in its sole discretion after the occurrence of the Closing (the "Sale Commencement Date") and shall end at each Store no later than August 31, 2018 

### 16. `BONTONSTORESINC_04_20_2018-EX-99.3-AGENCY AGREEMENT` — **Cap On Liability** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** In the event the Closing fails to occur, then, only upon entry of a final and non-appealable order of the Bankruptcy Court determining that such failure was the result of Purchaser's sole, material, non-excusable breach 

### 17. `EMERALDHEALTHTHERAPEUTICSINC_06_10_2020-EX-4.5-CONSULTING AGREEMENT - DR. GAETANO MORELLO N.D. INC.` — **Renewal Term** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** The parties may mutually agree to extend this Agreement in writing and all terms and conditions hereof shall remain in effect during any extension unless the parties agree otherwise.

### 18. `EMERALDHEALTHTHERAPEUTICSINC_06_10_2020-EX-4.5-CONSULTING AGREEMENT - DR. GAETANO MORELLO N.D. INC.` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** (e) "Change of control" means: (i) a person other than the current control person or persons of the Company (as that term is defined in the Securities Act (British Columbia) or other applicable securities legislation) be

### 19. `EMERALDHEALTHTHERAPEUTICSINC_06_10_2020-EX-4.5-CONSULTING AGREEMENT - DR. GAETANO MORELLO N.D. INC.` — **Non-Compete** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** The Contractor's performance of personal, business or charitable activities or service on any boards of any private or public companies, shall be deemed not to be preventing the Contractor from meeting his or her obligat

### 20. `ExactSciencesCorp_20180822_8-K_EX-10.1_11331629_EX-10.1_Promotion Agreement` — **Renewal Term** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** This Agreement may be renewed for an additional one year term ("Renewal Term") upon mutual written agreement of the Parties.

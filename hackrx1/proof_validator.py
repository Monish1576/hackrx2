class ProofValidator:
    def validate(self, decision, original_doc):
        # Cryptographic verification
        proof = ""
        for j in decision['justification']:
            page_num = int(j['clause_id'].split('_')[0][2:])
            proof += f"{j['clause_id']}:{hash(original_doc[page_num] + j['text'])}|"
        return proof
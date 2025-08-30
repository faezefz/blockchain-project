import random
from phe import paillier
import bc

country_public_key, country_private_key = paillier.generate_paillier_keypair()
local_chain = bc.BlockChain()
country_chain = bc.BlockChain()
voting_process = bc.VotingProcess()


# Criteria for voting
def is_eligible_for_mayor_vote(ip):
    return ip.startswith("192.168.")


def mayor_voting(encrypted_vote, ip):
    if is_eligible_for_mayor_vote(ip):
        if local_chain.assert_correct():
            local_chain.add_block(encrypted_vote)
            return True
    return False


def counting():
    current = local_chain.tail
    result = 0
    votes_for_a = 0
    votes_for_b = 0
    if not voting_process.get_status():
        while current.previous_block:
            decrypted_vote = country_private_key.decrypt(current.data)
            if decrypted_vote in [1, -1]:
                result += int(decrypted_vote)
                country_chain.add_block(decrypted_vote)
                if decrypted_vote == 1:
                    votes_for_a += 1
                else:
                    votes_for_b += 1
            current = current.previous_block
    data = "Candidate A votes: " + str(votes_for_a) + \
           "\nCandidate B votes: " + str(votes_for_b)
    if result == 0:
        data = data + "\nIt's a tie!"
    if result > 0:
        data = data + "\nThe winner is A"
    else:
        data = data + "\nThe winner is B"
    local_chain.add_block(data)
    country_chain.add_block(data)
    return data


def simulate_voting(n):
    if voting_process.get_status():
        for _ in range(n):
            choice: int = random.choice([1, -1])
            ip = random.choice(["192.168.0.1", "192.168.1.1", "10.0.0.1", "192.168.1.2", "192.168.0.1", "192.168.0.2"])
            encrypted_vote = country_public_key.encrypt(choice)
            mayor_voting(encrypted_vote, ip)


def main():
    # Simulate voting
    voting_process.start_voting()
    simulate_voting(20)
    simulate_voting(100)
    mayor_voting(country_public_key.encrypt(-1), '192.168.1.0')
    voting_process.stop_voting()

    result = counting()
    print(result)


if __name__ == '__main__':
    main()

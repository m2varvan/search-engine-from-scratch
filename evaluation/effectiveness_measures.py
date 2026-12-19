from evaluation.parsers import ResultsParser, QrelsParser
import math
from collections import defaultdict

def calculate_statistics(results_path, qrels_path):
    # Results is a dictionary called query_2_results where the key is the query_id and the value is a the Result class (Result(doc_id, score, rank))
    run_id, results = ResultsParser(results_path).parse()

    # Qrels returns a judgement dictionary containing the query-doc_id as the key and the Judgement Class (Judgement(query_id, doc_id, relevance)) as the value
    # Qrels also stores a dictionary (query_2_reldoc_nos) with the query_id as the key and all the relevant doc_id's associated with that query as the value
    qrels = QrelsParser(qrels_path).parse()

    # Ordered [map, p10, ndcg10, ndcg1000]
    per_topic_scores = defaultdict(list)

    per_topic_scores = calculate_ap_and_p10(per_topic_scores, results, qrels)

    per_topic_scores = ndcg_k(per_topic_scores, 10, results, qrels)

    per_topic_scores = ndcg_k(per_topic_scores, 1000, results, qrels)

    return per_topic_scores

def calculate_ap_and_p10(per_topic_scores, results, qrels):

    # Loop through the qrels in case one of the result files is missing a topic
    for query_id in qrels.get_query_ids():
        query_results = results.get_result(query_id) or []
        
        total_sum_in_numerator = 0

        # |R| is the total number of relevant documents for this query. 
        num_relevant_docs = len(qrels.query_2_reldoc_nos.get(query_id, set()))

        # This will be used for our precision at rank i formula
        num_rel_doc_at_i = 0

        # Sorted applies sorting rule in result class, where the results are sorted by score descending and ties are broken by docno
        for rank, result in enumerate(sorted(query_results), start = 1):

            # Record values in Results class
            doc_id = result.doc_id

            # Get relevance from qrels file
            relevance = qrels.get_relevance(query_id, doc_id)

            if relevance > 0:
                rel = 1
                num_rel_doc_at_i +=1
                precision_at_i = num_rel_doc_at_i / rank
                numerator_sum = rel * precision_at_i
                total_sum_in_numerator += numerator_sum

        # Calculate precision at rank 10
        # Get the top 10 results
        top_10 = sorted(query_results)[:10]

        # Count how many of the top 10 documents are relevant
        relevant_in_top_10 = 0

        for result in top_10:
            relevance = qrels.get_relevance(query_id, result.doc_id)

            if relevance > 0:
                relevant_in_top_10 += 1

        # Calculate Precision@10
        precision_at_10 = relevant_in_top_10 / 10

        if num_relevant_docs == 0:
            per_topic_scores[query_id].append(0)
            per_topic_scores[query_id].append(precision_at_10)

        else:
            average_precision = total_sum_in_numerator / num_relevant_docs
            per_topic_scores[query_id].append(average_precision)
            per_topic_scores[query_id].append(precision_at_10)
    

    return per_topic_scores

def ndcg_k(per_topic_scores, k, results, qrels):
    for query_id in qrels.get_query_ids():
        query_results = results.get_result(query_id) or []

        dcg_score = 0          
        for rank, result in enumerate(sorted(query_results)[:k], start = 1):
            doc_id = result.doc_id

            # Check if each doc is actually relevant, relevance is strictly binary so gain is either 1 or 0
            if qrels.get_relevance(query_id, doc_id) > 0:
                gain = 1
                discount = math.log2(rank + 1)
                dcg_score = dcg_score + (gain / discount)

        # Find the number of relevant docs for a single query
        relevant_docs = qrels.query_2_reldoc_nos.get(query_id, set())

        # The number of iterations for idcg is the minimum between the the number of rankings (k) we're calculating for and the number of relevant docs for the query
        iterations = min(k, len(relevant_docs))
        idcg_score = 0
        for rank in range(1, iterations + 1):
            gain = 1
            discount = math.log2(rank + 1)
            idcg_score = idcg_score + (gain/discount)

        if idcg_score == 0:
            ndcg_score = 0

        else:
            ndcg_score = dcg_score / idcg_score
        
        per_topic_scores[query_id].append(ndcg_score)

            
    return per_topic_scores

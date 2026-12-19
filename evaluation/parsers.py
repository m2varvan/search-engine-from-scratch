
from .Qrels import Qrels, Judgement
from .Results import Results, Result

# Author: Nimesh Ghelani based on code by Mark D. Smucker

class ResultsParser:
    class ResultsParseError(Exception):
        # ResultsParseError inherits from python's exception class
        pass


    def __init__(self, filename):
        self.filename = filename

    def parse(self):
        global_run_id = None
        history = set()
        results = Results()
        try:
            with open(self.filename) as f:
                for line in f:
                    line_components = line.strip().split()
                    if len(line_components) != 6:
                        raise ResultsParser.ResultsParseError('Lines in results file should have exactly 6 columns')

                    query_id, _, doc_id, rank, score, run_id = line_components
                    try:
                        rank = int(rank)
                    except:
                        raise ResultsParser.ResultsParseError("Rank could not be converted to an integer")
                    try:
                        score = float(score)
                    except:
                        raise ResultsParser.ResultsParseError("Score cannot be converted to a floating point number")

                    if global_run_id is None:
                        global_run_id = run_id
                    elif global_run_id != run_id:
                        raise ResultsParser.ResultsParseError('Mismatching runIDs in results file')

                    key = query_id + doc_id
                    if key in history:
                        raise ResultsParser.ResultsParseError('Duplicate query_id, doc_id in results file')
                    history.add(key)

                    results.add_result(query_id, Result(doc_id, score, rank))
        except OSError as error:
            raise ResultsParser.ResultsParseError(f"Could not open or read results file: {self.filename}") from error

        return global_run_id, results


class QrelsParser:
    class QrelsParseError(Exception):
        # QrelsParseError inherits from python's exception class        
        pass

    def __init__(self, filename):
        self.filename = filename

    def parse(self):
        qrels = Qrels()
        try:
            with open(self.filename) as f:
                for line in f:
                    line_components = line.strip().split()
                    if len(line_components) != 4:
                        raise QrelsParser.QrelsParseError("Line should have 4 columns")
                    query_id, _, doc_id, relevance = line_components
                    relevance = int(relevance)
                    qrels.add_judgement(Judgement(query_id, doc_id, relevance))
        except OSError as error:
            raise QrelsParser.QrelsParseError(f"Could not open or read qrels file: {self.filename}") from error
        return qrels


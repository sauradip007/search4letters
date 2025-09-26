from flask import Flask, render_template, request, escape

from search4letters import search4letters

app = Flask(__name__)

def is_valid_input(phrase: str, letters: str) -> tuple[bool, str | None]:
    if not isinstance(phrase, str) or not phrase.strip():
        return False, "Search phrase cannot be empty."
    if not isinstance(letters, str) or not letters.strip():
        return False, "Letters to search for cannot be empty."
    if not letters.isalpha():
        return False, "The letters field must contain only letters (a-z)."
    return True, None

def log_request(req: 'flask_request', res: str) -> None:
    with open('vsearch.log', 'a') as log:
        print(req.form, req.remote_addr, req.user_agent, res, file=log, sep='|')
        
@app.route('/search4letters', methods=['POST'])
def do_search() -> 'html':
    phrase = request.form['phrase']
    letters = request.form['letters']
    
    is_valid, error_msg = is_valid_input(phrase, letters)
    
    if not is_valid:
        log_request(request, f"ERROR: {error_msg}") 
        return render_template('entry.html', 
                               the_title='Welcome to search4letters on the web!',
                               the_error=error_msg,
                               the_phrase=phrase,
                               the_letters=letters)

    title = 'Here are your results:'
    results = str(search4letters(phrase, letters))
    log_request(request, results)
    return render_template('results.html', the_phrase=phrase, the_letters=letters, the_title=title, the_results=results,)

@app.route('/')
@app.route('/entry')
def entry_page() -> 'html':
    return render_template('entry.html', the_title='Welcome to search4letters on the web!')

@app.route('/viewlog')
def view_the_log() -> 'html':
    contents = []
    with open('vsearch.log') as log:
        for line in log:
            contents.append([])
            for item in line.split('|'):
                contents[-1].append(escape(item))
    titles = ('Form Data', 'Remote_addr', 'User_agent', 'Results')
    return render_template('viewlog.html', the_title='View Log', the_row_titles=titles, the_data=contents,)
    
if __name__ == '__main__':
    app.run(debug=True)
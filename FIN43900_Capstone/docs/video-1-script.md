# Video 1 

Hello, this is my FIN 43900 Capstone project, the Integrated Financial
Analysis System.

I used ChatGPT and Codex to help assemble parts of the application, debug code,
and organize documentation. I also used Purdue GenAI Studio, using
the `gpt-oss:120b` model, to generate an educational client letter based
on the robo-advisor's calculated evidence.

The AI tools assisted with development and explanation, but I am
responsible for checking the calculations, interpreting the results, and
making the final recommendations. This project is for educational
purposes and is not investment advice.

This is the Streamlit application. The system brings together three
components: an Apple corporate valuation model, a portfolio-management
component, and a robo-advisor that can generate a client letter.

For this video, I am focusing on the generative AI component: what
information it receives, how it generates the letter, and how I check
its output before relying on it.

Before the AI is called, the application collects the client's inputs,
including the investment horizon, emergency-fund status, maximum
acceptable 12-month loss, reaction to a market decline, and initial
investment.

The Python code calculates the allocation and historical risk measures
first. The AI does not calculate the portfolio statistics itself.
Instead, it receives a structured evidence object containing the
allocation, historical worst 12-month loss, dollar impact, whether the
loss fits the stated limit, and other supporting statistics.

This separation is important because the numerical analysis is performed
by the application's Python code, while the language model is used to
explain the results in a client-friendly format.

This file contains the AI client-letter function.

In `generate_letter`, the application reads the Purdue GenAI Studio
endpoint, API key, and model name from environment variables. The
credentials are kept outside the source code rather than being
hard-coded into the repository.

The prompt instructs the model to use only the supplied JSON evidence,
avoid adding numerical claims or guarantees, explain the allocation and
historical loss, and state explicitly when no tested allocation passes
the loss limit.

The application then sends that prompt to the configured model and
receives the generated letter.

I also want to emphasize that the AI is not being asked to independently
choose investments or establish that an allocation is suitable. Its role
is to turn already-calculated evidence into a readable explanation.

One issue I identified during review was that the initial AI-generated
explanation described the largest passing stock allocation in a
confusing or incorrect way. There was also a formatting issue involving
HTML line breaks.

I checked the wording against the application's actual loss-limit
results. The important distinction was that the largest passing stock
allocation was 50 percent under the 20-percent maximum-loss test, while
no tested stock-and-bond mix passed the 15-percent limit. The separate
60/40 example was an illustrative allocation, not the answer to the
20-percent test.

I corrected the implementation and reviewed the revised letter to make
sure those cases were distinguished clearly. This was a useful example
of why generated text should not be accepted automatically, even when it
sounds confident."

The code also includes a basic numerical audit. The `audit_numbers`
function collects numerical values from the evidence object, scans the
generated text for numerical claims, and flags numbers that do not match
the evidence.

This is a useful safeguard, but it is not a complete fact-checker. It
does not prove that every sentence is accurate or that the model has
interpreted the evidence correctly. That is why human review remains
necessary.

In the main application, the `Generate AI client letter` button calls
`generate_letter` and displays the returned letter. The application also
displays a warning if the audit identifies unsupported numerical
claims."

To summarize, the application uses Python to calculate and organize the
portfolio evidence, Purdue GenAI Studio to generate a written
explanation, and a numerical audit plus human review to help catch
unsupported claims.

The main lesson from this component is that generative AI can make
financial information easier to communicate, but its output still needs
to be challenged and checked against the underlying evidence.

Thank you.

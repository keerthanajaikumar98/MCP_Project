from pydantic import Field
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from mcp import types

#This server will be able to read the contents of a document and update the contents of a document

#creates our mcp server for us
mcp = FastMCP("DocumentMCP", log_level="ERROR")

#Keys are the name of the document and the values are the contents of the documents
docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# Tool to read a doc
@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string"
)
def read_document(
    doc_id: str = Field(description="Id of the document to read")
):
    if doc_id not in docs: 
        raise ValueError(f"Doc with id {doc_id} not found")
    
    return docs[doc_id]

#Tool to edit a doc
@mcp.tool(
    name="edit_document",
    description="Edit a document by replacing a string in the documents content with a new string"
)
def edit_doc(
    doc_id: str = Field(description="Id of the document that will be edited"),
    old_str: str = Field(description="The text to replace. Must match exactly, including white space"),
    new_str: str = Field(description=" the new test to insert in place of the old text")
):
    if doc_id not in docs: 
        raise ValueError(f"Doc with id {doc_id} not found")
    
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)

#Resource to return all doc ids
@mcp.resource(
    "docs://documents",
    mime_type="application/json",
)
def list_docs() -> list[str]:
    return list(docs.keys())

# Resource to return the contents of a particular doc/Templated Resource
@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"
)
def fetch_doc(doc_id: str) -> str: 
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    return docs[doc_id]

# Rewrite a doc in markdown format
@mcp.prompt(
    name="format",
    description="Rewrites contents of doc in markdown format"
)
def format_document(
    doc_id: str=Field (description="Id of the document to format")
) -> list[types.PromptMessage]:
    prompt = f"""
    Your goal is to reformat a document to be written with markdown syntax.PermissionError
    The id of the document you need to reformat is: 
    <document_id>
    {doc_id}
    </document_id>

    Add in headers, bullet points, tables, etc as necessary. Use the 'edit_document' tool to edit teh document
    """

    return [base.UserMessage(prompt)]

# TODO: Write a prompt to summarize a doc

if __name__ == "__main__":
    mcp.run(transport="stdio")

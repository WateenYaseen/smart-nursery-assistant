# Smart Nursery Assistant — Data Model

**Program:** IEEE WIE JS Mentorship Program 2026
**Track:** AI & Programming
**Status:** Conceptual model; Plant storage implemented in T03
**Last Updated:** 2026-12-10

This document describes the main information the Smart Nursery Assistant needs to store and how the information is related.

The model describes the planned application data. T03 implements only the initial Plant table; the related entities below remain conceptual until their assigned tickets.

## 1. Plant

Represents one individual plant registered by the owner.

**Fields:**

- **`id`:** Automatically generated unique integer primary key for the individual plant.
- **`name`:** Required owner-entered plant name/common name. It is not unique; each individual plant receives a separate ID.
- **`registered_at`:** Automatically generated registration date and time, stored by SQLite in UTC.
- **`notes`:** Optional nullable text entered by the owner.
- **`image_reference`:** Optional nullable text reference. T03 does not upload or store image files; image handling is deferred to T07.

**Relationships:**

- One plant can have many inspections.
- One plant can have many care actions.
- One plant can have many recommendations.
- One plant can have one or more related assistant conversations.

Each individual plant must have its own record, even if several plants have the same name.

The owner selects an existing plant or creates a new record before starting an inspection. The system does not automatically match uploaded images to individual plant records in the first version.

A plant record can be created without an image or notes.

T03 creates a database table only for Plant. The relationships above describe future records and do not create additional tables in this ticket.

## 2. Inspection

Represents one image-based inspection performed for an individual plant.

**Fields:**

- **Inspection ID:** Unique identifier for the inspection.
- **Plant ID:** Identifies the plant being inspected.
- **Inspection Date:** Date and time of the inspection.
- **Image References:** References to the submitted inspection image or images.
- **Predicted Plant Name:** Possible common plant name, when identification is supported by the selected model.
- **Identification Confidence:** Confidence information for plant identification, only when available and supported by the model.
- **Possible Conditions:** Supported possible diseases or visible problems.
- **Supporting Symptoms:** Visible signs associated with the assessment.
- **Water-Need Estimate:** Qualitative watering guidance, when supported by available information.
- **Care Guidance:** Relevant care instructions provided for the plant.
- **Assessment Notes:** Uncertainty, limitations, or additional information.
- **Inspection Status:** Processing or result status, such as pending, completed, or failed.

**Relationships:**

- Each inspection belongs to one plant.
- One plant can have many inspections.
- An inspection may have multiple associated recommendations.
- An inspection may be referenced in an assistant conversation.

An inspection result represents an AI-assisted assessment, not a guaranteed diagnosis.

The selected plant record remains the plant being inspected. Any predicted plant name is an assessment result and must not automatically change the owner's selected plant record.

Identification confidence must not be displayed or stored as a guaranteed measure of correctness. It should only be used if the selected model provides meaningful confidence information.

The system should communicate uncertainty when the available image or information is insufficient.

## 3. Care Action

Represents a care action the owner confirms was actually performed on an individual plant.

**Fields:**

- **Action ID:** Unique identifier for the care action.
- **Plant ID:** Identifies the plant receiving care.
- **Action Type:** Type of care, such as watering, treatment, cleaning, or other care.
- **Action Date:** Date and time the action was performed.
- **Action Details:** Optional additional information entered by the owner.
- **Related Recommendation ID:** Optional reference to the recommendation that led to the action.

**Relationships:**

- Each care action belongs to one plant.
- A care action may be associated with one recommendation.

Only actions explicitly entered or confirmed by the owner are stored as performed actions.

Displaying a recommendation does not automatically create a care-action record.

## 4. Recommendation

Represents an action suggested by the system for an individual plant.

**Fields:**

- **Recommendation ID:** Unique identifier for the recommendation.
- **Plant ID:** Identifies the related plant.
- **Related Inspection ID:** Inspection that led to the recommendation, when applicable.
- **Suggested Action:** Recommended next step.
- **Reason:** Explanation for the recommendation.
- **Priority:** Relative attention priority, only when supported and available.
- **Creation Date:** Date and time the recommendation was generated.
- **Status:** Current status, such as pending or dismissed. A recommendation may be considered completed only after the owner confirms that the related action was performed.

**Relationships:**

- Each recommendation belongs to one plant.
- A recommendation may be linked to one inspection.
- A recommendation may be linked to a care action when the owner confirms that the suggested action was performed.

A recommendation must not be marked as completed merely because it was displayed.

Completion requires owner confirmation and must be consistent with the related care-action record.

## 5. Plant Care Knowledge

Represents reference information used to provide plant-care guidance and support the assistant.

**Fields:**

- **Knowledge ID:** Unique identifier for the knowledge entry.
- **Plant Type:** Plant type or common name the information relates to.
- **Watering Guidance:** General watering method and guidance.
- **General Care:** Relevant care information.
- **Common Conditions:** Supported common diseases or problems.
- **Symptoms:** Associated visible symptoms.
- **Treatment Guidance:** Available treatment information.
- **Information Source:** Source of the reference information.
- **Language:** Language of the information, when available.

**Relationships:**

- Plant-care knowledge can be used when generating inspection explanations and recommendations.
- Plant-care knowledge can be used by the conversational assistant when answering plant-related questions.

Reference information should be based on suitable sources. The system should not present unsupported treatment advice as confirmed fact.

The final knowledge sources and supported plant categories have not yet been selected.

## 6. Assistant Conversation

Represents a conversation between the owner and the AI plant-care assistant.

**Fields:**

- **Conversation ID:** Unique identifier for the conversation.
- **Plant ID:** Optional reference to the individual plant related to the conversation.
- **Creation Date:** Date and time the conversation started.
- **Last Updated:** Date and time of the most recent conversation activity.
- **Conversation Title:** Optional short title or description.
- **Conversation Status:** Current status, such as active or archived, if conversation management is supported.

**Relationships:**

- A conversation may be associated with one plant.
- One plant can have many related conversations.
- One conversation contains many messages.

A conversation without a selected plant may still be used for general nursery or plant-care questions.

When a plant is selected, the assistant should use its relevant available record, inspection history, care actions, and reference information.

The owner should be able to return to previous conversations when conversation history is available and implemented.

## 7. Assistant Message

Represents one message exchanged within an assistant conversation.

**Fields:**

- **Message ID:** Unique identifier for the message.
- **Conversation ID:** Identifies the conversation containing the message.
- **Sender:** Indicates whether the message was written by the owner or generated by the assistant.
- **Message Content:** Text content of the message.
- **Message Date:** Date and time the message was created.
- **Related Inspection ID:** Optional reference to an inspection discussed in the message.

**Relationships:**

- Each message belongs to one conversation.
- A conversation can contain many messages.
- A message may reference an inspection when relevant.

Messages must remain associated with their original conversation so the assistant can use the available context when continuing the discussion.

The current MVP chat interface does not assume image attachments within chat messages.

## 8. Image Reference

Represents a stored image associated with a plant record or inspection.

**Fields:**

- **Image ID:** Unique identifier for the image.
- **Plant ID:** Related plant, when applicable.
- **Inspection ID:** Related inspection, when applicable.
- **Image Location:** Reference or path to the stored image.
- **Upload Date:** Date and time the image was uploaded.
- **Image Type:** Purpose of the image, such as plant image or inspection image.

**Relationships:**

- An image may be associated with one plant.
- An image may be associated with an inspection.
- An inspection may have one or more associated images.

The actual image file may be stored separately from the main application data. The database will retain the reference needed to retrieve it.

The image-storage method will be evaluated and selected during T07. This conceptual model does not assume a specific storage technology.

## 9. Relationship Summary

- **Plant → Inspections:** One-to-many.
- **Plant → Care Actions:** One-to-many.
- **Plant → Recommendations:** One-to-many.
- **Plant → Assistant Conversations:** One-to-many or none.
- **Inspection → Recommendations:** One-to-many or none.
- **Recommendation → Care Action:** One-to-zero-or-one, when the owner confirms a related action.
- **Conversation → Assistant Messages:** One-to-many.
- **Plant Care Knowledge → Inspection Assessment:** Reference information used when relevant.
- **Plant Care Knowledge → Assistant Responses:** Reference information used when relevant.
- **Inspection → Images:** One-to-many or none.
- **Plant → Plant Image:** Optional image reference.

## 10. Data Handling Rules

The following rules describe how the application should handle its information:

1. Each individual plant must have a separate record.
2. Every inspection must be associated with the plant selected by the owner.
3. Previous inspection results and related images must remain associated with the relevant plant.
4. Care actions must only be stored as performed after owner confirmation.
5. Recommendations must remain separate from completed care actions.
6. A recommendation must not be considered completed unless the owner confirms the related action.
7. Assistant messages must belong to their original conversation.
8. Conversations should use plant-specific context when a plant is selected and relevant.
9. Optional information may remain empty when it is not available.
10. Uncertain AI results must not be stored or displayed as guaranteed diagnoses.
11. Predicted plant information must not automatically replace the owner's selected plant record.
12. Image references must point to the corresponding stored files.
13. The application must not assume that ordinary images provide actual soil-moisture measurements.

## 11. Scope and Implementation Notes

This is a conceptual data model for the first version of Smart Nursery Assistant.

The model supports the planned application screens:

- **Login:** Supports the application entry flow. Authentication-specific data and implementation details remain undecided.
- **Home Dashboard:** Uses available plant records, recent inspections, and recommendations.
- **My Plants:** Uses registered individual plant records.
- **Add Plant:** Creates a new individual plant record.
- **Plant Details:** Uses plant information, inspection history, recommendations, and care actions.
- **Plant Inspection / Results:** Uses inspection records, image references, assessment results, and recommendations.
- **AI Assistant Chat:** Uses conversations, messages, selected plant context, inspection history, care actions, and plant-care knowledge.

The model does not require IoT sensor records, automatic irrigation data, employee management, inventory, sales, or accounting features in the first version.

SQLite is selected for initial plant-record storage in T03. The image-storage method, authentication implementation, AI model, and detailed implementation structure remain open for their relevant tickets.

The image-storage method will be evaluated and selected during T07. Other open decisions will be documented when they are evaluated and approved.
